import urllib.error

import pytest

from cbs_aliquota_api.core.aliquota import ErroDeEntrada
from cbs_aliquota_api.core.cache import CacheTTL
from cbs_aliquota_api.core.webhook import (
    RegistroWebhooks,
    assinar,
    entregar,
    montar_evento,
    validar_url_webhook,
)


@pytest.mark.parametrize(
    "url",
    [
        "http://exemplo.com.br/hook",
        "https://localhost/hook",
        "https://servidor.local/hook",
        "https://127.0.0.1/hook",
        "https://10.0.0.5/hook",
        "https://usuario:senha@exemplo.com.br/hook",
        "https://exemplo.com.br:8443/hook",
        "",
        123,
    ],
)
def test_url_webhook_recusada(url: object) -> None:
    with pytest.raises(ErroDeEntrada):
        validar_url_webhook(url)


def test_registro_assinatura_e_limites() -> None:
    registro = RegistroWebhooks()
    assinatura = registro.registrar(
        "https://exemplo.com.br/hooks/cbs", ["regra.atualizada", "regra.atualizada"], "s" * 20
    )
    assert assinatura.publica()["eventos"] == ["regra.atualizada"]
    assert "segredo" not in assinatura.publica()
    assert registro.obter(assinatura.id) is assinatura
    assert registro.obter("x") is None
    with pytest.raises(ErroDeEntrada):
        registro.registrar("https://exemplo.com.br/h", ["outro"], "s" * 20)
    with pytest.raises(ErroDeEntrada):
        registro.registrar("https://exemplo.com.br/h", ["regra.teste"], "curto")
    with pytest.raises(ErroDeEntrada):
        montar_evento("outro")


def test_entrega_assinada_e_falhas() -> None:
    registro = RegistroWebhooks()
    assinatura = registro.registrar("https://exemplo.com.br/h", ["regra.teste"], "s" * 20)
    evento = montar_evento("regra.teste")
    capturado = {}

    class Resposta:
        status = 204

        def __enter__(self):  # type: ignore[no-untyped-def]
            return self

        def __exit__(self, *args):  # type: ignore[no-untyped-def]
            return False

    def abrir(pedido, timeout):  # type: ignore[no-untyped-def]
        capturado["assinatura"] = pedido.headers.get("X-cbs-assinatura")
        capturado["corpo"] = pedido.data
        return Resposta()

    resultado = entregar(assinatura, evento, resolver=lambda host: True, abrir=abrir)
    assert resultado == {"entregue": True, "status_http": 204, "tentativas": 1}
    assert capturado["assinatura"] == assinar("s" * 20, capturado["corpo"])

    bloqueado = entregar(assinatura, evento, resolver=lambda host: False, abrir=abrir)
    assert bloqueado["entregue"] is False

    def abrir_erro(pedido, timeout):  # type: ignore[no-untyped-def]
        raise urllib.error.HTTPError(pedido.full_url, 500, "erro", None, None)

    assert (
        entregar(
            assinatura, evento, resolver=lambda h: True, abrir=abrir_erro, dormir=lambda _: None
        )["status_http"]
        == 500
    )

    def abrir_rede(pedido, timeout):  # type: ignore[no-untyped-def]
        raise urllib.error.URLError("sem rede")

    assert (
        entregar(
            assinatura, evento, resolver=lambda h: True, abrir=abrir_rede, dormir=lambda _: None
        )["entregue"]
        is False
    )


def test_cache_ttl() -> None:
    cache = CacheTTL(validade_segundos=60)
    chamadas = []
    assert cache.obter_ou_calcular("k", lambda: chamadas.append(1) or 42) == 42
    assert cache.obter_ou_calcular("k", lambda: 0) == 42
    resumo = cache.resumo()
    assert resumo["acertos"] == 1
    assert resumo["falhas"] == 1
