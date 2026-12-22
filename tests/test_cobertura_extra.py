import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from cbs_aliquota_api import app as modulo_app
from cbs_aliquota_api.app import criar_app
from cbs_aliquota_api.config import Config
from cbs_aliquota_api.core import dados as modulo_dados
from cbs_aliquota_api.core.aliquota import ErroDeEntrada
from cbs_aliquota_api.core.webhook import (
    MAX_ASSINATURAS,
    RegistroWebhooks,
    _host_resolve_para_publico,
    entregar,
    montar_evento,
)


def test_disparar_webhook_com_entrega_simulada(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        modulo_app, "entregar", lambda assinatura, evento: {"entregue": True, "status_http": 200}
    )
    api = TestClient(criar_app(Config(limite_requisicoes_minuto=1000)))
    registro = api.post(
        "/v1/webhooks",
        json={
            "url": "https://exemplo.com.br/hooks/cbs",
            "eventos": ["regra.atualizada", "regra.teste"],
            "segredo": "segredo-de-teste-123456",
        },
    )
    assinatura_id = registro.json()["assinatura"]["id"]
    teste = api.post(f"/v1/webhooks/{assinatura_id}/disparar-teste")
    assert teste.json()["entregue"] is True
    mudancas = api.post(
        f"/v1/webhooks/{assinatura_id}/disparar-mudancas", params={"desde": "2026.12.11"}
    )
    assert mudancas.json()["evento"] == "regra.atualizada"


def test_resolucao_de_host_publico_e_privado(monkeypatch: pytest.MonkeyPatch) -> None:
    def falso_getaddrinfo(host, porta, proto=0):  # type: ignore[no-untyped-def]
        enderecos = {
            "publico.exemplo": "93.184.216.34",
            "privado.exemplo": "192.168.0.10",
        }
        if host not in enderecos:
            raise OSError("sem resolucao")
        return [(2, 1, 6, "", (enderecos[host], porta))]

    monkeypatch.setattr("cbs_aliquota_api.core.webhook.socket.getaddrinfo", falso_getaddrinfo)
    assert _host_resolve_para_publico("publico.exemplo") is True
    assert _host_resolve_para_publico("privado.exemplo") is False
    assert _host_resolve_para_publico("inexistente.exemplo") is False


def test_limite_de_assinaturas_e_status_de_erro() -> None:
    registro = RegistroWebhooks()
    for numero in range(MAX_ASSINATURAS):
        registro.registrar(f"https://exemplo{numero}.com.br/h", ["regra.teste"], "s" * 20)
    with pytest.raises(ErroDeEntrada):
        registro.registrar("https://exemplo.com.br/h", ["regra.teste"], "s" * 20)

    class Resposta:
        status = 500

        def __enter__(self):  # type: ignore[no-untyped-def]
            return self

        def __exit__(self, *args):  # type: ignore[no-untyped-def]
            return False

    assinatura = registro.listar()[0]
    objeto = registro.obter(assinatura["id"])
    assert objeto is not None
    resultado = entregar(
        objeto,
        montar_evento("regra.teste"),
        resolver=lambda host: True,
        abrir=lambda pedido, timeout: Resposta(),
    )
    assert resultado == {"entregue": False, "status_http": 500, "tentativas": 1}


def test_dados_invalidos_por_ramo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CBS_ALIQUOTA_DADOS", str(tmp_path))
    base = json.loads(
        (Path(__file__).parents[1] / "data" / "regra-cbs-ibs.json").read_text(encoding="utf-8")
    )

    def gravar(dados: object) -> None:
        (tmp_path / "regra-cbs-ibs.json").write_text(json.dumps(dados), encoding="utf-8")

    gravar([1, 2])
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
    gravar({"regra": "texto"})
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
    quebrado = json.loads(json.dumps(base))
    quebrado["regra"]["cbs_padrao_2027_percentual"] = 9.9
    gravar(quebrado)
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
    quebrado = json.loads(json.dumps(base))
    quebrado["regra"]["destaque_obrigatorio_desde"] = "2027-01-01"
    gravar(quebrado)
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
    quebrado = json.loads(json.dumps(base))
    quebrado["fontes"] = []
    gravar(quebrado)
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
    quebrado = json.loads(json.dumps(base))
    del quebrado["fontes"][0]["fonte"]
    gravar(quebrado)
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
