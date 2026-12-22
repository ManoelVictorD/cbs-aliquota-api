"""Núcleo da regra CBS e IBS: alíquota, destaque, vigência e fonte.

Recorte declarado: regra geral e classes de redução informadas por quem
chama (a API não classifica produto nem serviço), anos de 2026 a 2028,
documentos NF-e modelo 55 e NFC-e modelo 65 com cronograma de destaque
conferido. Fora do recorte, a resposta devolve null com o motivo, nunca
um número inventado. Não substitui orientação fiscal.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

VERSAO_DADOS = "2026.12.22"
CBS_TESTE_2026 = Decimal("0.9")
IBS_ESTADUAL_TESTE_2026 = Decimal("0.1")
IBS_MUNICIPAL_TESTE_2026 = Decimal("0.0")
CBS_REFERENCIA_2027 = Decimal("10.5")
REDUCAO_CBS_2027_2028 = Decimal("0.1")
CBS_PADRAO_2027 = CBS_REFERENCIA_2027 - REDUCAO_CBS_2027_2028
IBS_ESTADUAL_2027_2028 = Decimal("0.05")
IBS_MUNICIPAL_2027_2028 = Decimal("0.05")
REDUTOR_ADMINISTRACAO_PUBLICA_2027 = Decimal("0.397")
DESTAQUE_OBRIGATORIO_DESDE = date(2026, 8, 3)
COBRANCA_CBS_DESDE = date(2027, 1, 1)

REGIMES = (
    "lucro_real",
    "lucro_presumido",
    "simples_nacional",
    "simples_regime_regular",
    "mei",
)
REGIMES_REGULARES = ("lucro_real", "lucro_presumido", "simples_regime_regular")
DOCUMENTOS = ("nfe_55", "nfce_65", "nfse", "cte_57", "mdfe_58", "outro_dfe")
DOCUMENTOS_CRONOGRAMA_CONFERIDO = ("nfe_55", "nfce_65")
OPERACOES = (
    "padrao",
    "reducao_60",
    "reducao_30",
    "aliquota_zero",
    "cesta_basica",
    "administracao_publica",
)
FATORES_REDUCAO = {
    "padrao": Decimal("1"),
    "reducao_60": Decimal("0.4"),
    "reducao_30": Decimal("0.7"),
    "aliquota_zero": Decimal("0"),
    "cesta_basica": Decimal("0"),
    "administracao_publica": Decimal("1"),
}
CAMPOS_ACEITOS = {"regime", "documento", "operacao", "data_emissao", "valor_base", "uf_destino"}
VALOR_BASE_MAXIMO = Decimal("999999999.99")
AVISO_FISCAL = (
    "Resposta de apoio a integração, com recorte declarado e fonte citada. "
    "Não substitui orientação fiscal nem a conferência da norma vigente na emissão."
)


class ErroDeEntrada(ValueError):
    """Entrada fora do contrato; a mensagem nunca ecoa o valor recebido."""


@dataclass(frozen=True)
class Entrada:
    regime: str
    documento: str
    operacao: str
    data_emissao: date
    valor_base: Decimal | None = None
    uf_destino: str | None = None


def _texto_opcao(dados: dict[str, Any], campo: str, opcoes: tuple[str, ...]) -> str:
    valor = dados.get(campo)
    if not isinstance(valor, str) or valor not in opcoes:
        raise ErroDeEntrada(f"{campo}: valor obrigatório entre {', '.join(opcoes)}")
    return valor


def _data_emissao(dados: dict[str, Any]) -> date:
    valor = dados.get("data_emissao")
    if not isinstance(valor, str):
        raise ErroDeEntrada("data_emissao: data ISO obrigatória, por exemplo 2027-01-15")
    try:
        data = date.fromisoformat(valor.strip())
    except ValueError:
        raise ErroDeEntrada("data_emissao: data ISO obrigatória, por exemplo 2027-01-15") from None
    if not date(2020, 1, 1) <= data <= date(2035, 12, 31):
        raise ErroDeEntrada("data_emissao: fora do intervalo suportado de 2020 a 2035")
    return data


def para_decimal(valor: object, campo: str) -> Decimal:
    """Converte valor monetário sem passar por float binário no cálculo."""
    if isinstance(valor, bool) or valor is None or isinstance(valor, (list, dict)):
        raise ErroDeEntrada(f"{campo}: número obrigatório, por exemplo 1000 ou 1000,50")
    texto = (
        str(valor).strip().replace(".", "").replace(",", ".") if isinstance(valor, str) else None
    )
    try:
        numero = Decimal(texto) if texto is not None else Decimal(str(valor))
    except Exception:
        raise ErroDeEntrada(f"{campo}: número obrigatório, por exemplo 1000 ou 1000,50") from None
    if not numero.is_finite() or numero <= 0 or numero > VALOR_BASE_MAXIMO:
        raise ErroDeEntrada(f"{campo}: valor positivo até {VALOR_BASE_MAXIMO} obrigatório")
    expoente = numero.as_tuple().exponent
    if isinstance(expoente, int) and -expoente > 2:
        raise ErroDeEntrada(f"{campo}: no máximo duas casas decimais")
    return numero


def entrada_de_dict(dados: object) -> Entrada:
    if not isinstance(dados, dict):
        raise ErroDeEntrada("corpo: objeto JSON obrigatório")
    desconhecidos = sorted(set(dados) - CAMPOS_ACEITOS)
    if desconhecidos:
        raise ErroDeEntrada(f"campos não aceitos: {', '.join(desconhecidos)}")
    uf = dados.get("uf_destino")
    if uf is not None and (not isinstance(uf, str) or not re.fullmatch(r"[A-Z]{2}", uf)):
        raise ErroDeEntrada("uf_destino: sigla de UF com duas letras maiusculas")
    valor_base = dados.get("valor_base")
    return Entrada(
        regime=_texto_opcao(dados, "regime", REGIMES),
        documento=_texto_opcao(dados, "documento", DOCUMENTOS),
        operacao=_texto_opcao(dados, "operacao", OPERACOES),
        data_emissao=_data_emissao(dados),
        valor_base=para_decimal(valor_base, "valor_base") if valor_base is not None else None,
        uf_destino=uf,
    )


def _percentual(valor: Decimal | None) -> float | None:
    return float(valor) if valor is not None else None


def _valor_centavos(base: Decimal | None, aliquota: Decimal | None) -> int | None:
    if base is None or aliquota is None:
        return None
    return int((base * aliquota).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def formatar_reais(centavos: int | None) -> str | None:
    if centavos is None:
        return None
    sinal = "-" if centavos < 0 else ""
    absoluto = abs(centavos)
    inteiro = f"{absoluto // 100:,}".replace(",", ".")
    return f"{sinal}R$ {inteiro},{absoluto % 100:02d}"


def _destaque(entrada: Entrada) -> dict[str, Any]:
    data = entrada.data_emissao
    if data < date(2026, 1, 1):
        return {
            "obrigatorio": False,
            "desde": None,
            "rejeicao_sefaz": None,
            "observacao": "Antes de 2026 não havia destaque de CBS e IBS no recorte desta API.",
        }
    if entrada.regime in ("simples_nacional", "mei"):
        return {
            "obrigatorio": False,
            "desde": None,
            "rejeicao_sefaz": None,
            "observacao": (
                "No recorte declarado, Simples Nacional sem opção pelo regime regular e MEI "
                "recolhem no DAS e não destacam pela regra geral. Confirme o cronograma do "
                "Ato Conjunto RFB/CGIBS nº 4/2026, alterado pelo nº 7/2026, para o seu documento."
            ),
        }
    if entrada.documento not in DOCUMENTOS_CRONOGRAMA_CONFERIDO:
        return {
            "obrigatorio": None,
            "desde": None,
            "rejeicao_sefaz": None,
            "observacao": (
                "Cronograma deste documento não conferido nesta versão dos dados: o Ato "
                "Conjunto RFB/CGIBS nº 4/2026 fixa datas por documento. Null significa "
                "não publicado no recorte, nunca dispensa presumida."
            ),
        }
    obrigatorio = data >= DESTAQUE_OBRIGATORIO_DESDE
    return {
        "obrigatorio": obrigatorio,
        "desde": DESTAQUE_OBRIGATORIO_DESDE.isoformat(),
        "rejeicao_sefaz": False if data.year == 2026 else None,
        "observacao": (
            "NF-e modelo 55 e NFC-e modelo 65 do regime regular: destaque obrigatório "
            "desde 03/08/2026. Em 2026 a Sefaz ainda não rejeita a nota sem os campos "
            "(Nota Técnica 2025.002, versão 1.61, de 09/12/2026, rejeição so em "
            "homologação, produção sem data publicada), mas a obrigação ja vale. "
            "Para 2027 em diante, a data de rejeição em produção não estava publicada "
            "na conferência de 22/12/2026."
            if obrigatorio
            else "Antes de 03/08/2026 o destaque na NF-e e na NFC-e do regime regular "
            "ainda não era obrigatório pelo cronograma conferido."
        ),
    }


def _fase_e_aliquotas(entrada: Entrada) -> dict[str, Any]:
    data = entrada.data_emissao
    fator = FATORES_REDUCAO[entrada.operacao]
    vazio: dict[str, Decimal | None] = {
        "cbs": None,
        "ibs_estadual": None,
        "ibs_municipal": None,
    }
    if data < date(2026, 1, 1):
        return {
            "fase": "anterior_ao_teste",
            "aliquotas": vazio,
            "cobranca_cbs": False,
            "vigencia": {"inicio": None, "fim": "2025-12-31"},
            "fundamento": "CBS e IBS entram em teste em 2026 (LC nº 214/2025, arts. 343 e 346).",
            "avisos": ["Data anterior ao ano de teste: alíquotas não se aplicam."],
        }
    if data.year == 2026:
        avisos = [
            "Ano de teste: destaque com alíquotas de teste e dispensa do recolhimento "
            "da CBS e do IBS no recorte declarado.",
            "A classe de redução informada foi aplicada de forma proporcional as "
            "alíquotas de teste; a classificação da operação e de quem chama.",
        ]
        if entrada.operacao == "administracao_publica":
            avisos.append(
                "O redutor de 39,7% da administração pública foi fixado para 2027 "
                "(Resolução do Senado nº 61/2026) e não foi aplicado ao teste de 2026."
            )
        return {
            "fase": "teste_2026",
            "aliquotas": {
                "cbs": CBS_TESTE_2026 * fator,
                "ibs_estadual": IBS_ESTADUAL_TESTE_2026 * fator,
                "ibs_municipal": IBS_MUNICIPAL_TESTE_2026 * fator,
            },
            "cobranca_cbs": False,
            "vigencia": {"inicio": "2026-01-01", "fim": "2026-12-31"},
            "fundamento": (
                "LC nº 214/2025, art. 343 (IBS estadual de teste) e art. 346 (CBS de teste)."
            ),
            "avisos": avisos,
        }
    if data.year == 2027:
        cbs = CBS_PADRAO_2027 * fator
        if entrada.operacao == "administracao_publica":
            cbs = CBS_PADRAO_2027 * (Decimal("1") - REDUTOR_ADMINISTRACAO_PUBLICA_2027)
        return {
            "fase": "cobranca_2027",
            "aliquotas": {
                "cbs": cbs,
                "ibs_estadual": IBS_ESTADUAL_2027_2028 * fator,
                "ibs_municipal": IBS_MUNICIPAL_2027_2028 * fator,
            },
            "cobranca_cbs": True,
            "vigencia": {"inicio": "2027-01-01", "fim": "2027-12-31"},
            "fundamento": (
                "EC nº 132/2023 (ADCT, arts. 126 e 127), LC nº 214/2025, arts. 344 e 347, "
                "e Resolução do Senado nº 61, de 10/12/2026 (referência da CBS de 10,5% "
                "para 2027, menos 0,1 ponto percentual: padrão de 10,4%)."
            ),
            "avisos": [
                "PIS e Cofins extintos em 01/01/2027 para o regime regular; a CBS passa "
                "a ser cobrada e o IBS segue em 0,1% (0,05% estadual e 0,05% municipal).",
                "Redução de classe aplicada de forma proporcional, inclusive sobre o "
                "desconto de 0,1 ponto percentual (LC nº 214/2025, art. 347, parágrafo 1).",
            ],
        }
    if data.year == 2028:
        return {
            "fase": "transicao_2028",
            "aliquotas": {
                "cbs": None,
                "ibs_estadual": IBS_ESTADUAL_2027_2028 * fator,
                "ibs_municipal": IBS_MUNICIPAL_2027_2028 * fator,
            },
            "cobranca_cbs": True,
            "vigencia": {"inicio": "2028-01-01", "fim": "2028-12-31"},
            "fundamento": (
                "LC nº 214/2025, arts. 344 e 347: IBS de 0,1% e desconto de 0,1 ponto "
                "percentual na CBS também em 2028."
            ),
            "avisos": [
                "Alíquota de referência da CBS de 2028 ainda não fixada na conferência "
                "de 22/12/2026: CBS devolvida como null, com a formula referência do ano "
                "menos 0,1 ponto percentual. Não reutilize os 10,4% de 2027 em 2028.",
            ],
        }
    return {
        "fase": "fora_do_recorte",
        "aliquotas": vazio,
        "cobranca_cbs": None,
        "vigencia": {"inicio": "2029-01-01", "fim": None},
        "fundamento": "Transicao do IBS de 2029 a 2033 e referência anual da CBS (LC nº 214/2025).",
        "avisos": [
            "A partir de 2029 o IBS sobe de forma gradual e a referência da CBS e anual: "
            "esta versão dos dados não pública alíquota para esse periodo. Null com "
            "motivo, nunca projecao inventada.",
        ],
    }


def consultar(entrada: Entrada) -> dict[str, Any]:
    """Responde alíquota, destaque, vigência, valores e fontes do recorte."""
    fase = _fase_e_aliquotas(entrada)
    alíquotas: dict[str, Decimal | None] = fase["aliquotas"]
    if entrada.regime in ("simples_nacional", "mei") and entrada.data_emissao >= date(2026, 1, 1):
        alíquotas = {"cbs": None, "ibs_estadual": None, "ibs_municipal": None}
        fase["avisos"].append(
            "Regime sem destaque pela regra geral no recorte: alíquotas de destaque "
            "devolvidas como null. Quem opta pelo regime regular de CBS e IBS usa "
            "regime simples_regime_regular."
        )
    ibs_total = (
        alíquotas["ibs_estadual"] + alíquotas["ibs_municipal"]
        if alíquotas["ibs_estadual"] is not None and alíquotas["ibs_municipal"] is not None
        else None
    )
    valor_cbs = _valor_centavos(entrada.valor_base, alíquotas["cbs"])
    valor_ibs = _valor_centavos(entrada.valor_base, ibs_total)
    return {
        "regime": entrada.regime,
        "documento": entrada.documento,
        "operacao": entrada.operacao,
        "data_emissao": entrada.data_emissao.isoformat(),
        "uf_destino": entrada.uf_destino,
        "fase": fase["fase"],
        "aliquota_cbs_percentual": _percentual(alíquotas["cbs"]),
        "aliquota_ibs_estadual_percentual": _percentual(alíquotas["ibs_estadual"]),
        "aliquota_ibs_municipal_percentual": _percentual(alíquotas["ibs_municipal"]),
        "aliquota_ibs_total_percentual": _percentual(ibs_total),
        "valor_base_centavos": (
            int(entrada.valor_base * 100) if entrada.valor_base is not None else None
        ),
        "valor_cbs_centavos": valor_cbs,
        "valor_ibs_centavos": valor_ibs,
        "valor_cbs": formatar_reais(valor_cbs),
        "valor_ibs": formatar_reais(valor_ibs),
        "destaque": _destaque(entrada),
        "cobranca_cbs": fase["cobranca_cbs"],
        "vigencia": fase["vigencia"],
        "fundamento": fase["fundamento"],
        "fontes": ["lc-214-2025", "resolução-senado-61-2026", "ato-conjunto-rfb-cgibs-4-2026"],
        "avisos": [*fase["avisos"], AVISO_FISCAL],
        "recorte": (
            "Regra geral e classe de redução informada por quem chama; a API não "
            "classifica produto, serviço nem NCM. Cronograma de destaque conferido "
            "para NF-e modelo 55 e NFC-e modelo 65 do regime regular."
        ),
        "versao_dados": VERSAO_DADOS,
    }


MUDANCAS: tuple[dict[str, str], ...] = (
    {
        "versao_dados": "2026.08.03",
        "data": "2026-08-03",
        "tipo": "destaque_obrigatorio",
        "resumo": "Destaque de CBS e IBS obrigatório na NF-e e na NFC-e do regime regular.",
        "fonte": "Ato Conjunto RFB/CGIBS n. 4, de 30/07/2026",
    },
    {
        "versao_dados": "2026.11.19",
        "data": "2026-11-19",
        "tipo": "levantamento_destaque",
        "resumo": (
            "Receita, CGIBS e CFC anunciam orientação a pouco mais de 25 mil contadores, "
            "responsáveis por cerca de 72 mil empresas com destaque ausente ou parcial "
            "nos 30 dias anteriores a 15/11/2026, entre quem emitiu mais de 150 DF-e."
        ),
        "fonte": "Ministério da Fazenda, Receita Federal, CGIBS e CFC, 19/11/2026",
    },
    {
        "versao_dados": "2026.12.11",
        "data": "2026-12-11",
        "tipo": "aliquota_referencia",
        "resumo": "Referencia da CBS de 2027 fixada em 10,5%; padrão aplicavel de 10,4%.",
        "fonte": "Resolução do Senado nº 61, de 10/12/2026, publicada em 11/12/2026",
    },
    {
        "versao_dados": "2027.01.01",
        "data": "2027-01-01",
        "tipo": "inicio_cobranca",
        "resumo": "CBS cobrada, PIS e Cofins extintos e IBS em 0,1% em 2027 e 2028.",
        "fonte": "EC nº 132/2023 e LC nº 214/2025, arts. 344 e 347",
    },
)


def mudancas_desde(versao: str | None) -> dict[str, Any]:
    """Lista mudanças posteriores a versão informada, para polling e webhook."""
    if versao is not None and not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", versao):
        raise ErroDeEntrada("desde: versão no formato AAAA.MM.DD, por exemplo 2026.12.11")
    itens = [item for item in MUDANCAS if versao is None or item["versao_dados"] > versao]
    return {"desde": versao, "versao_dados_atual": VERSAO_DADOS, "mudancas": itens}
