"""API HTTP da cbs-aliquota-api.

Superficie pequena e auditavel: consulta de alíquota e destaque, regra
com fonte, mudanças para polling, webhook assinado de mudança, cache
com ETag e auditoria so com contagens. Sem banco e sem dado pessoal
persistido. Não substitui orientação fiscal.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
import uuid
from collections import Counter, defaultdict, deque
from typing import Any

from fastapi import FastAPI, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .config import Config
from .core.aliquota import (
    DOCUMENTOS,
    OPERACOES,
    REGIMES,
    VERSAO_DADOS,
    ErroDeEntrada,
    consultar,
    entrada_de_dict,
    mudancas_desde,
)
from .core.cache import CacheTTL
from .core.dados import carregar_frescor, carregar_regra
from .core.webhook import EVENTOS, RegistroWebhooks, entregar, montar_evento

logger = logging.getLogger("cbs_aliquota_api.auditoria")

DESCRICAO = (
    "Recebe regime, documento, operação e data de emissão e devolve alíquota de "
    "CBS e IBS, obrigação de destacar, vigência e fonte da norma, com webhook de "
    "mudança de regra, OpenAPI, cache com ETag e auditoria sem dado pessoal. "
    "Recorte declarado: regra geral e classe de redução informada por quem chama; "
    "cronograma de destaque conferido para NF-e modelo 55 e NFC-e modelo 65 do "
    "regime regular. Não substitui orientação fiscal."
)


class ConsultaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    regime: str = Field(examples=["lucro_presumido"], description=f"Um de: {', '.join(REGIMES)}")
    documento: str = Field(examples=["nfe_55"], description=f"Um de: {', '.join(DOCUMENTOS)}")
    operacao: str = Field(examples=["padrao"], description=f"Um de: {', '.join(OPERACOES)}")
    data_emissao: str = Field(examples=["2027-01-15"], description="Data ISO da emissão")
    valor_base: float | str | None = Field(
        default=None, examples=[1000], description="Valor base opcional em reais"
    )
    uf_destino: str | None = Field(default=None, examples=["MG"])

    @field_validator("valor_base", mode="before")
    @classmethod
    def _valor_base_sem_booleano(cls, valor: object) -> object:
        # true viraria 1.0 na coerção e passaria como R$ 1,00.
        if isinstance(valor, bool):
            raise ValueError("valor_base: número obrigatório")
        return valor


class WebhookEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: str = Field(examples=["https://exemplo.com.br/hooks/cbs"])
    eventos: list[str] = Field(
        examples=[["regra.atualizada"]], description=f"Valores entre: {', '.join(EVENTOS)}"
    )
    segredo: str = Field(description="Segredo de 16 a 200 caracteres, nunca devolvido")


def _erro(status: int, codigo: str, mensagem: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"erro": {"codigo": codigo, "mensagem": mensagem}},
    )


def criar_app(config: Config | None = None) -> FastAPI:
    config = config or Config.do_ambiente()
    regra_dados = carregar_regra()
    frescor = carregar_frescor()
    cache = CacheTTL()
    webhooks = RegistroWebhooks()
    contagens: Counter[str] = Counter()

    app = FastAPI(
        title="cbs-aliquota-api",
        description=DESCRICAO,
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
    )
    historico: dict[str, deque[float]] = defaultdict(deque)

    @app.middleware("http")
    async def proteções(request: Request, call_next: Any) -> Any:
        início = time.monotonic()
        request_id = uuid.uuid4().hex
        cliente = request.client.host if request.client else "desconhecido"
        agora = time.monotonic()
        fila = historico[cliente]
        while fila and agora - fila[0] > 60:
            fila.popleft()
        if len(fila) >= config.limite_requisicoes_minuto:
            resposta = _erro(429, "limite_de_requisicoes", "Muitas requisições; tente em 1 minuto.")
            resposta.headers["Retry-After"] = "60"
            return resposta
        fila.append(agora)
        tamanho = request.headers.get("content-length")
        if tamanho and tamanho.isdigit() and int(tamanho) > config.tamanho_maximo_corpo_bytes:
            return _erro(413, "corpo_muito_grande", "Corpo acima do tamanho máximo aceito.")
        resposta = await call_next(request)
        resposta.headers["X-Request-Id"] = request_id
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Referrer-Policy"] = "no-referrer"
        if "cache-control" not in resposta.headers:
            resposta.headers["Cache-Control"] = "no-store"
        resposta.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        contagens[f"{request.method} {request.url.path} {resposta.status_code}"] += 1
        logger.info(
            "auditoria rota=%s método=%s status=%s duracao_ms=%.1f request_id=%s",
            request.url.path,
            request.method,
            resposta.status_code,
            (time.monotonic() - início) * 1000,
            request_id,
        )
        return resposta

    @app.exception_handler(ErroDeEntrada)
    async def tratar_erro_entrada(_request: Request, exc: ErroDeEntrada) -> JSONResponse:
        return _erro(422, "entrada_invalida", str(exc))

    @app.exception_handler(RequestValidationError)
    async def tratar_validacao(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        return _erro(422, "entrada_invalida", "Parametros inválidos; confira a documentação.")

    @app.exception_handler(404)
    async def tratar_404(_request: Request, _exc: Exception) -> JSONResponse:
        return _erro(404, "nao_encontrado", "Rota não encontrada.")

    @app.exception_handler(405)
    async def tratar_405(_request: Request, _exc: Exception) -> JSONResponse:
        return _erro(405, "metodo_nao_permitido", "Método não permitido nesta rota.")

    def com_etag(request: Request, corpo: dict[str, Any]) -> JSONResponse:
        bruto = json.dumps(corpo, ensure_ascii=False, sort_keys=True).encode("utf-8")
        etag = '"' + hashlib.sha256(bruto).hexdigest()[:32] + '"'
        cabeçalhos = {"ETag": etag, "Cache-Control": "public, max-age=300"}
        if request.headers.get("if-none-match") == etag:
            return JSONResponse(status_code=304, content=None, headers=cabeçalhos)
        return JSONResponse(content=corpo, headers=cabeçalhos)

    @app.get("/health", tags=["operacao"])
    async def health() -> dict[str, Any]:
        return {"status": "ok", "servico": "cbs-aliquota-api", "versao": "1.0.0"}

    @app.get("/v1/regra", tags=["regra"])
    async def regra(request: Request) -> JSONResponse:
        corpo = cache.obter_ou_calcular(
            "regra",
            lambda: {
                "regra": regra_dados["regra"],
                "metodologia_resumo": regra_dados["metodologia_resumo"],
                "versao_dados": VERSAO_DADOS,
                "frescor": frescor,
            },
        )
        return com_etag(request, corpo)

    @app.get("/v1/fontes", tags=["regra"])
    async def fontes(request: Request) -> JSONResponse:
        corpo = cache.obter_ou_calcular(
            "fontes", lambda: {"fontes": regra_dados["fontes"], "frescor": frescor}
        )
        return com_etag(request, corpo)

    @app.get("/v1/metodologia", tags=["regra"])
    async def metodologia() -> dict[str, Any]:
        return {
            "resumo": regra_dados["metodologia_resumo"],
            "modelo_declarado": [
                "A classe de redução e informada por quem chama; a API não classifica "
                "produto, serviço nem NCM.",
                "2026 e ano de teste: CBS de 0,9% e IBS estadual de 0,1% no destaque, "
                "sem cobrança no recorte declarado.",
                "2027: referência da CBS de 10,5% menos 0,1 ponto percentual, padrão de "
                "10,4%, com IBS de 0,1% dividido em 0,05% estadual e 0,05% municipal.",
                "2028: IBS de 0,1% conhecido e CBS como null até a referência do ano "
                "ser fixada; reutilizar 10,4% em 2028 e erro.",
                "Destaque conferido para NF-e modelo 55 e NFC-e modelo 65 do regime "
                "regular desde 03/08/2026; outro documento devolve null com motivo.",
                "Valores em centavos inteiros, arredondamento metade para cima, sem "
                "float binario no cálculo.",
            ],
            "limites": [
                "Não emite nota, não valida XML e não substitui orientação fiscal.",
                "Não cobre crédito, split payment, imposto seletivo nem regime especifico "
                "de setor fora das classes declaradas.",
                "Webhook local em memória: reiniciar o serviço apaga assinaturas; para "
                "produção, persista no seu sistema e use o polling de /v1/mudancas.",
            ],
            "frescor": frescor,
        }

    @app.get("/v1/mudancas", tags=["regra"])
    async def mudancas(
        request: Request,
        desde: str | None = Query(default=None, examples=["2026.12.11"]),
    ) -> JSONResponse:
        corpo = mudancas_desde(desde)
        corpo["frescor"] = frescor
        return com_etag(request, corpo)

    def _consultar(dados: dict[str, Any]) -> dict[str, Any]:
        resultado = consultar(entrada_de_dict(dados))
        resultado["frescor"] = frescor
        return resultado

    @app.post("/v1/aliquota", tags=["consulta"])
    async def post_aliquota(entrada: ConsultaEntrada) -> dict[str, Any]:
        return _consultar(entrada.model_dump(exclude_none=True))

    @app.get("/v1/aliquota", tags=["consulta"])
    async def get_aliquota(
        regime: str = Query(examples=["lucro_presumido"]),
        documento: str = Query(examples=["nfe_55"]),
        operacao: str = Query(examples=["padrao"]),
        data_emissao: str = Query(examples=["2027-01-15"]),
        valor_base: str | None = Query(default=None, examples=["1000"]),
        uf_destino: str | None = Query(default=None, examples=["MG"]),
    ) -> dict[str, Any]:
        dados: dict[str, Any] = {
            "regime": regime,
            "documento": documento,
            "operacao": operacao,
            "data_emissao": data_emissao,
        }
        if valor_base is not None:
            dados["valor_base"] = valor_base
        if uf_destino is not None:
            dados["uf_destino"] = uf_destino
        return _consultar(dados)

    @app.post("/v1/webhooks", tags=["webhook"], status_code=201)
    async def registrar_webhook(entrada: WebhookEntrada) -> dict[str, Any]:
        assinatura = webhooks.registrar(entrada.url, entrada.eventos, entrada.segredo)
        return {
            "assinatura": assinatura.publica(),
            "assinatura_cabecalho": "X-Cbs-Assinatura: sha256=<hmac do corpo com o seu segredo>",
            "observacao": "Assinatura local em memória; o segredo não e devolvido.",
        }

    @app.get("/v1/webhooks", tags=["webhook"])
    async def listar_webhooks() -> dict[str, Any]:
        return {"assinaturas": webhooks.listar()}

    @app.post("/v1/webhooks/{assinatura_id}/disparar-teste", tags=["webhook"])
    async def disparar_teste(assinatura_id: str) -> JSONResponse:
        assinatura = webhooks.obter(assinatura_id)
        if assinatura is None:
            return _erro(404, "nao_encontrado", "Assinatura não encontrada.")
        evento = montar_evento("regra.teste")
        # Entrega é rede síncrona com retry limitado: fora do event loop.
        resultado = await run_in_threadpool(entregar, assinatura, evento)
        return JSONResponse(content={"evento": evento["tipo"], **resultado})

    @app.post("/v1/webhooks/{assinatura_id}/disparar-mudancas", tags=["webhook"])
    async def disparar_mudancas(
        assinatura_id: str, desde: str | None = Query(default=None)
    ) -> JSONResponse:
        assinatura = webhooks.obter(assinatura_id)
        if assinatura is None:
            return _erro(404, "nao_encontrado", "Assinatura não encontrada.")
        evento = montar_evento("regra.atualizada", desde)
        # Entrega é rede síncrona com retry limitado: fora do event loop.
        resultado = await run_in_threadpool(entregar, assinatura, evento)
        return JSONResponse(content={"evento": evento["tipo"], **resultado})

    @app.get("/v1/auditoria/resumo", tags=["operacao"])
    async def auditoria_resumo() -> dict[str, Any]:
        return {
            "contagens": dict(sorted(contagens.items())),
            "cache": cache.resumo(),
            "observacao": "Somente contagens por rota e status; sem IP, sem corpo, sem segredo.",
        }

    return app


app = criar_app()
