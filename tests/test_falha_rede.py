"""Injeção de falha de rede (fault injection) na entrega do webhook.

Equivalente gratuito ao toxiproxy, só com a biblioteca padrão: um proxy
TCP local entre a entrega e um servidor HTTP local, com toxics de
latência (toxic latency), corte de conexão e timeout. Prova com socket
de verdade, no CI a cada push, que a entrega tem retry com limite,
espera crescente e degradação visível no resultado, sem travar nem
falhar em silêncio. A superfície de rede do produto é só a entrega do
webhook; a consulta em si não chama rede.
"""

import socket
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from cbs_aliquota_api.core.webhook import RegistroWebhooks, entregar, montar_evento


class _Destino(BaseHTTPRequestHandler):
    recebidos = 0

    def do_POST(self) -> None:  # noqa: N802, nome da biblioteca padrão
        corpo = self.rfile.read(int(self.headers.get("content-length") or 0))
        assert corpo
        type(self).recebidos += 1
        self.send_response(204)
        self.end_headers()

    def log_message(self, *args: object) -> None:
        pass


class ProxyFalhaRede:
    """Proxy TCP com toxics: simula latência, corte e timeout reais."""

    def __init__(self, porta_destino: int) -> None:
        self.porta_destino = porta_destino
        self.cortes_restantes = 0
        self.toxic_latency_ms = 0
        self.toxic_timeout_segundos = 0.0
        self._ouvinte = socket.socket()
        self._ouvinte.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._ouvinte.bind(("127.0.0.1", 0))
        self._ouvinte.listen(8)
        self.porta = self._ouvinte.getsockname()[1]
        self._ativo = True
        threading.Thread(target=self._aceitar, daemon=True).start()

    def fechar(self) -> None:
        self._ativo = False
        self._ouvinte.close()

    def _aceitar(self) -> None:
        while self._ativo:
            try:
                conexao, _ = self._ouvinte.accept()
            except OSError:
                return
            threading.Thread(target=self._tratar, args=(conexao,), daemon=True).start()

    def _tratar(self, conexao: socket.socket) -> None:
        with conexao:
            if self.cortes_restantes > 0:
                self.cortes_restantes -= 1
                return  # corte: fecha sem responder
            if self.toxic_timeout_segundos:
                time.sleep(self.toxic_timeout_segundos)
                return  # timeout: segura até o cliente desistir
            dados = b""
            while b"\r\n\r\n" not in dados:
                parte = conexao.recv(65536)
                if not parte:
                    return
                dados += parte
            cabecalho, corpo = dados.split(b"\r\n\r\n", 1)
            tamanho = 0
            for linha in cabecalho.split(b"\r\n")[1:]:
                if linha.lower().startswith(b"content-length:"):
                    tamanho = int(linha.split(b":", 1)[1])
            while len(corpo) < tamanho:
                corpo += conexao.recv(65536)
            with socket.create_connection(("127.0.0.1", self.porta_destino), timeout=5) as destino:
                destino.sendall(cabecalho + b"\r\n\r\n" + corpo)
                resposta = b""
                while True:
                    parte = destino.recv(65536)
                    if not parte:
                        break
                    resposta += parte
            if self.toxic_latency_ms:
                time.sleep(self.toxic_latency_ms / 1000)
            conexao.sendall(resposta)


def _cenario() -> tuple[ThreadingHTTPServer, ProxyFalhaRede]:
    _Destino.recebidos = 0
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), _Destino)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor, ProxyFalhaRede(servidor.server_address[1])


def _abrir_pelo_proxy(proxy: ProxyFalhaRede):  # type: ignore[no-untyped-def]
    def abrir(pedido, timeout):  # type: ignore[no-untyped-def]
        local = urllib.request.Request(  # noqa: S310, proxy local do teste
            f"http://127.0.0.1:{proxy.porta}/hook",
            data=pedido.data,
            method="POST",
            headers=dict(pedido.headers),
        )
        return urllib.request.urlopen(local, timeout=timeout)  # noqa: S310

    return abrir


def _assinatura():  # type: ignore[no-untyped-def]
    registro = RegistroWebhooks()
    return registro.registrar("https://exemplo.com.br/h", ["regra.teste"], "s" * 20)


def test_fault_injection_latencia_entrega_dentro_do_timeout() -> None:
    servidor, proxy = _cenario()
    try:
        proxy.toxic_latency_ms = 300
        inicio = time.monotonic()
        resultado = entregar(
            _assinatura(),
            montar_evento("regra.teste"),
            resolver=lambda host: True,
            abrir=_abrir_pelo_proxy(proxy),
            timeout_segundos=2.0,
            dormir=lambda _: None,
        )
        assert resultado == {"entregue": True, "status_http": 204, "tentativas": 1}
        assert time.monotonic() - inicio >= 0.3
        assert _Destino.recebidos == 1
    finally:
        proxy.fechar()
        servidor.shutdown()


def test_fault_injection_corte_recupera_com_retry_limitado() -> None:
    servidor, proxy = _cenario()
    try:
        proxy.cortes_restantes = 2
        esperas: list[float] = []
        resultado = entregar(
            _assinatura(),
            montar_evento("regra.teste"),
            resolver=lambda host: True,
            abrir=_abrir_pelo_proxy(proxy),
            timeout_segundos=2.0,
            dormir=esperas.append,
        )
        assert resultado == {"entregue": True, "status_http": 204, "tentativas": 3}
        assert esperas == [0.5, 1.0]
        assert _Destino.recebidos == 1
    finally:
        proxy.fechar()
        servidor.shutdown()


def test_fault_injection_corte_permanente_degrada_visivel_e_para_no_limite() -> None:
    servidor, proxy = _cenario()
    try:
        proxy.cortes_restantes = 99
        inicio = time.monotonic()
        resultado = entregar(
            _assinatura(),
            montar_evento("regra.teste"),
            resolver=lambda host: True,
            abrir=_abrir_pelo_proxy(proxy),
            timeout_segundos=2.0,
            dormir=lambda _: None,
        )
        assert resultado["entregue"] is False
        assert resultado["tentativas"] == 3
        assert "falha de rede" in resultado["motivo"]
        assert _Destino.recebidos == 0
        assert time.monotonic() - inicio < 5
    finally:
        proxy.fechar()
        servidor.shutdown()


def test_fault_injection_timeout_degrada_visivel() -> None:
    servidor, proxy = _cenario()
    try:
        proxy.toxic_timeout_segundos = 1.5
        resultado = entregar(
            _assinatura(),
            montar_evento("regra.teste"),
            resolver=lambda host: True,
            abrir=_abrir_pelo_proxy(proxy),
            tentativas_maximas=2,
            timeout_segundos=0.3,
            dormir=lambda _: None,
        )
        assert resultado["entregue"] is False
        assert resultado["tentativas"] == 2
        assert "tempo esgotado" in resultado["motivo"]
    finally:
        proxy.fechar()
        servidor.shutdown()


def test_retry_so_para_falha_transitoria_e_com_teto() -> None:
    assinatura = _assinatura()
    evento = montar_evento("regra.teste")
    chamadas = {"n": 0}

    class Resposta:
        status = 204

        def __enter__(self):  # type: ignore[no-untyped-def]
            return self

        def __exit__(self, *args):  # type: ignore[no-untyped-def]
            return False

    def abrir_5xx_depois_ok(pedido, timeout):  # type: ignore[no-untyped-def]
        chamadas["n"] += 1
        if chamadas["n"] == 1:
            raise urllib.error.HTTPError(pedido.full_url, 503, "erro", None, None)
        return Resposta()

    resultado = entregar(
        assinatura,
        evento,
        resolver=lambda host: True,
        abrir=abrir_5xx_depois_ok,
        dormir=lambda _: None,
    )
    assert resultado == {"entregue": True, "status_http": 204, "tentativas": 2}

    def abrir_4xx(pedido, timeout):  # type: ignore[no-untyped-def]
        chamadas["n"] += 1
        raise urllib.error.HTTPError(pedido.full_url, 404, "erro", None, None)

    antes = chamadas["n"]
    resultado = entregar(
        assinatura, evento, resolver=lambda host: True, abrir=abrir_4xx, dormir=lambda _: None
    )
    assert resultado["tentativas"] == 1
    assert chamadas["n"] == antes + 1

    def abrir_sempre_rede(pedido, timeout):  # type: ignore[no-untyped-def]
        chamadas["n"] += 1
        raise urllib.error.URLError("sem rede")

    antes = chamadas["n"]
    resultado = entregar(
        assinatura,
        evento,
        resolver=lambda host: True,
        abrir=abrir_sempre_rede,
        tentativas_maximas=99,
        dormir=lambda _: None,
    )
    assert resultado["tentativas"] == 3
    assert chamadas["n"] == antes + 3
