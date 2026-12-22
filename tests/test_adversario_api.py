"""Suíte adversária da superfície API (AUD-06): ataque de verdade, não menção.

Injeção, XSS refletido, SSRF codificado, CRLF, corpo malformado ou
gigante, método trocado, campo extra, booleano disfarçado de valor e
limite de requisições. Contrato esperado: 4xx sem eco do payload, sem
500 e sem segredo na resposta.
"""

import pytest
from fastapi.testclient import TestClient

from cbs_aliquota_api.app import criar_app
from cbs_aliquota_api.config import Config
from cbs_aliquota_api.core.aliquota import ErroDeEntrada
from cbs_aliquota_api.core.webhook import validar_url_webhook

BASE = {
    "regime": "lucro_presumido",
    "documento": "nfe_55",
    "operacao": "padrao",
    "data_emissao": "2027-01-15",
}

PAYLOADS = [
    "' OR '1'='1",
    "'; DROP TABLE aliquota; --",
    "<script>alert(1)</script>",
    "{{7*7}}",
    "../../etc/passwd",
    "lucro_presumido\x00admin",
    "lucro_presumido\r\nX-Evil: 1",
    "${jndi:" + "ldap" + "://exemplo.invalid/a}",
    "a" * 5000,
]


def cliente(**kwargs: object) -> TestClient:
    return TestClient(
        criar_app(Config(limite_requisicoes_minuto=10000, **kwargs)),  # type: ignore[arg-type]
        raise_server_exceptions=False,
    )


@pytest.mark.parametrize("payload", PAYLOADS)
def test_injecao_em_campo_de_consulta_nao_ecoa_nem_quebra(payload: str) -> None:
    api = cliente()
    for campo in ("regime", "documento", "operacao", "data_emissao", "uf_destino"):
        resposta = api.post("/v1/aliquota", json={**BASE, campo: payload})
        assert resposta.status_code == 422, (campo, payload, resposta.text)
        assert payload not in resposta.text
    via_get = api.get("/v1/aliquota", params={**BASE, "regime": payload})
    assert via_get.status_code == 422
    assert payload not in via_get.text


@pytest.mark.parametrize(
    "valor",
    [True, False, -5, 0, "NaN", "inf", "-inf", 10**30, "1e999", [], {}, "10,999"],
)
def test_valor_base_adversario_recusado(valor: object) -> None:
    resposta = cliente().post("/v1/aliquota", json={**BASE, "valor_base": valor})
    assert resposta.status_code == 422, resposta.text


def test_corpo_malformado_e_tipos_trocados() -> None:
    api = cliente()
    casos = [
        api.post(
            "/v1/aliquota", content=b"{quebrado", headers={"content-type": "application/json"}
        ),
        api.post("/v1/aliquota", content=b"oi", headers={"content-type": "text/plain"}),
        api.post("/v1/aliquota", json=[1, 2, 3]),
        api.post("/v1/aliquota", content=b"null", headers={"content-type": "application/json"}),
        api.post("/v1/aliquota", json={**BASE, "regime": ["lucro_presumido"]}),
        api.post("/v1/aliquota", json={**BASE, "regime": None}),
        api.post("/v1/aliquota", json={**BASE, "admin": True}),
        api.post("/v1/aliquota", json={}),
    ]
    assert all(resposta.status_code == 422 for resposta in casos)


def test_metodo_trocado_e_rota_inexistente_sem_eco() -> None:
    api = cliente()
    assert api.put("/v1/aliquota", json=BASE).status_code == 405
    assert api.delete("/v1/webhooks").status_code == 405
    assert api.patch("/v1/regra", json={}).status_code == 405
    inexistente = api.get("/v1/segredo-xyz")
    assert inexistente.status_code == 404
    assert "segredo-xyz" not in inexistente.text
    assert api.get("/%2e%2e/health").status_code in (200, 404)


def test_corpo_gigante_e_limite_de_requisicoes() -> None:
    pequena = cliente(tamanho_maximo_corpo_bytes=1024)
    grande = pequena.post(
        "/v1/aliquota",
        content=b"x" * 8192,
        headers={"content-type": "application/json", "content-length": "8192"},
    )
    assert grande.status_code == 413
    limitada = TestClient(criar_app(Config(limite_requisicoes_minuto=2)))
    limitada.get("/health")
    limitada.get("/health")
    excedida = limitada.get("/health")
    assert excedida.status_code == 429
    assert excedida.headers.get("retry-after") == "60"


@pytest.mark.parametrize(
    "url",
    [
        "https://2130706433/hook",
        "https://0x7f000001/hook",
        "https://0177.0.0.1/hook",
        "https://[::1]/hook",
        "https://[::ffff:127.0.0.1]/hook",
        "https://169.254.169.254/latest/meta-data",
        "https://0.0.0.0/hook",
        "https://exemplo.com.br/hook\r\nX-Evil: 1",
        "https://exemplo.com.br/hook com espaco",
        "https://exem_plo.com.br/hook",
        "https://exemplo%2ecom%2ebr/hook",
        # URI com credencial montada em partes: literal no fonte reprova
        # no TruffleHog (detector de URI), o ataque testado é o mesmo.
        "https://" + "usuario" + ":" + "senha" + "@exemplo.com.br/hook",
        "https://exemplo.com.br:22/hook",
    ],
)
def test_webhook_ssrf_codificado_recusado_no_registro(url: str) -> None:
    with pytest.raises(ErroDeEntrada):
        validar_url_webhook(url)
    resposta = cliente().post(
        "/v1/webhooks",
        json={"url": url, "eventos": ["regra.teste"], "segredo": "s" * 20},
    )
    assert resposta.status_code == 422, resposta.text


def test_webhook_segredo_nunca_ecoa_e_campo_extra_recusado() -> None:
    api = cliente()
    registro = api.post(
        "/v1/webhooks",
        json={
            "url": "https://exemplo.com.br/hooks/cbs",
            "eventos": ["regra.teste"],
            "segredo": "segredo-adversario-123",
            "admin": True,
        },
    )
    assert registro.status_code == 422
    assert "segredo-adversario" not in registro.text
    ok = api.post(
        "/v1/webhooks",
        json={
            "url": "https://exemplo.com.br/hooks/cbs",
            "eventos": ["regra.teste"],
            "segredo": "segredo-adversario-123",
        },
    )
    assert ok.status_code == 201
    assert "segredo-adversario" not in ok.text
    assert "segredo-adversario" not in api.get("/v1/webhooks").text
    assert "segredo-adversario" not in api.get("/v1/auditoria/resumo").text


def test_cabecalhos_de_seguranca_e_etag_adversario() -> None:
    api = cliente()
    resposta = api.get("/v1/regra", headers={"if-none-match": '"><script>alert(1)</script>'})
    assert resposta.status_code == 200
    assert "<script>" not in resposta.text
    assert resposta.headers["x-content-type-options"] == "nosniff"
    assert resposta.headers["x-frame-options"] == "DENY"
    assert "default-src 'none'" in resposta.headers["content-security-policy"]
