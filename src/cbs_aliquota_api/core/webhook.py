"""Webhook de mudança de regra: validação anti-SSRF, assinatura e entrega.

A assinatura e local e em memória (serviço local, sem banco). A entrega
so acontece por disparo explicito, para URL https pública na porta 443,
sem credencial embutida, sem redirect e com corpo assinado por
HMAC-SHA256 no cabeçalho X-Cbs-Assinatura. O segredo nunca e devolvido
depois do registro.
"""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json
import re
import socket
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse

from .aliquota import VERSAO_DADOS, ErroDeEntrada, mudancas_desde

EVENTOS = ("regra.atualizada", "regra.teste")
MAX_ASSINATURAS = 50
# Entrega com retry limitado: no máximo 3 tentativas, só para falha
# transitória (rede, tempo esgotado ou HTTP 5xx), com espera crescente
# entre tentativas. Erro 4xx não repete. O resultado declara quantas
# tentativas houve e o motivo da degradação, nunca falha em silêncio.
TENTATIVAS_MAXIMAS = 3
ESPERA_BASE_SEGUNDOS = 0.5
TIMEOUT_ENTREGA_SEGUNDOS = 10.0
_HOST_NUMERICO = re.compile(r"^(0x[0-9a-f]+|[0-9]+)(\.(0x[0-9a-f]+|[0-9]+))*$")


def validar_url_webhook(url: object) -> str:
    if not isinstance(url, str) or len(url) > 500:
        raise ErroDeEntrada("url: URL https obrigatória, com no máximo 500 caracteres")
    if any(ord(caractere) <= 0x20 or ord(caractere) == 0x7F for caractere in url.strip()):
        raise ErroDeEntrada("url: espaço ou caractere de controle não aceito")
    partes = urlparse(url.strip())
    if partes.scheme != "https" or not partes.hostname:
        raise ErroDeEntrada("url: somente https com host")
    if partes.username or partes.password:
        raise ErroDeEntrada("url: credencial embutida não aceita")
    if partes.port not in (None, 443):
        raise ErroDeEntrada("url: somente a porta 443")
    host = partes.hostname.lower()
    if host in ("localhost",) or host.endswith((".local", ".internal", ".lan")):
        raise ErroDeEntrada("url: host local não aceito")
    if "%" in host or "_" in host:
        raise ErroDeEntrada("url: host com caractere não aceito")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None and not ip.is_global:
        raise ErroDeEntrada("url: endereço IP não público não aceito")
    if ip is None and _HOST_NUMERICO.match(host):
        # 2130706433, 0x7f000001 e 0177.0.0.1 são 127.0.0.1 disfarçado:
        # host só numérico que não é IP literal válido não entra.
        raise ErroDeEntrada("url: host numérico codificado não aceito")
    return url.strip()


def _host_resolve_para_publico(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except OSError:
        return False
    if not infos:
        return False
    for info in infos:
        try:
            if not ipaddress.ip_address(info[4][0]).is_global:
                return False
        except ValueError:
            return False
    return True


def assinar(segredo: str, corpo: bytes) -> str:
    return "sha256=" + hmac.new(segredo.encode("utf-8"), corpo, hashlib.sha256).hexdigest()


def montar_evento(tipo: str, desde: str | None = None) -> dict[str, Any]:
    if tipo not in EVENTOS:
        raise ErroDeEntrada(f"evento: valor obrigatório entre {', '.join(EVENTOS)}")
    return {
        "id": uuid.uuid4().hex,
        "tipo": tipo,
        "versao_dados": VERSAO_DADOS,
        "mudancas": mudancas_desde(desde)["mudancas"] if tipo == "regra.atualizada" else [],
    }


@dataclass
class Assinatura:
    id: str
    url: str
    eventos: tuple[str, ...]
    segredo: str = field(repr=False)

    def publica(self) -> dict[str, Any]:
        return {"id": self.id, "url": self.url, "eventos": list(self.eventos)}


class RegistroWebhooks:
    """Assinaturas em memória, com teto e sem devolver segredo."""

    def __init__(self) -> None:
        self._itens: dict[str, Assinatura] = {}

    def registrar(self, url: object, eventos: object, segredo: object) -> Assinatura:
        url_valida = validar_url_webhook(url)
        if (
            not isinstance(eventos, list)
            or not eventos
            or any(evento not in EVENTOS for evento in eventos)
        ):
            raise ErroDeEntrada(f"eventos: lista com valores entre {', '.join(EVENTOS)}")
        if not isinstance(segredo, str) or not 16 <= len(segredo) <= 200:
            raise ErroDeEntrada("segredo: texto de 16 a 200 caracteres obrigatório")
        if len(self._itens) >= MAX_ASSINATURAS:
            raise ErroDeEntrada("limite de assinaturas locais atingido")
        assinatura = Assinatura(
            id=uuid.uuid4().hex,
            url=url_valida,
            eventos=tuple(dict.fromkeys(eventos)),
            segredo=segredo,
        )
        self._itens[assinatura.id] = assinatura
        return assinatura

    def listar(self) -> list[dict[str, Any]]:
        return [item.publica() for item in self._itens.values()]

    def obter(self, assinatura_id: str) -> Assinatura | None:
        return self._itens.get(assinatura_id)


class _SemRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


def entregar(
    assinatura: Assinatura,
    evento: dict[str, Any],
    *,
    resolver: Callable[[str], bool] = _host_resolve_para_publico,
    abrir: Callable[..., Any] | None = None,
    tentativas_maximas: int = TENTATIVAS_MAXIMAS,
    timeout_segundos: float = TIMEOUT_ENTREGA_SEGUNDOS,
    dormir: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Entrega um evento assinado; erro de rede vira resultado, não exceção.

    Falha transitória (rede, tempo esgotado ou HTTP 5xx) repete até o
    limite de tentativas, com espera crescente. O resultado sempre
    declara ``tentativas`` e, na falha, o ``motivo`` da degradação:
    quem chama enxerga a falha de rede em vez de silêncio.
    """
    host = urlparse(assinatura.url).hostname or ""
    if not resolver(host):
        return {
            "entregue": False,
            "tentativas": 0,
            "motivo": "host não resolve para endereço público",
        }
    corpo = json.dumps(evento, ensure_ascii=False, sort_keys=True).encode("utf-8")
    abridor = abrir or urllib.request.build_opener(_SemRedirect()).open
    limite = max(1, min(tentativas_maximas, TENTATIVAS_MAXIMAS))
    ultimo: dict[str, Any] = {"entregue": False, "motivo": "falha de rede ou tempo esgotado"}
    for tentativa in range(1, limite + 1):
        pedido = urllib.request.Request(  # noqa: S310, URL https validada anti-SSRF
            assinatura.url, data=corpo, method="POST"
        )
        pedido.add_header("Content-Type", "application/json")
        pedido.add_header("X-Cbs-Evento", str(evento["tipo"]))
        pedido.add_header("X-Cbs-Assinatura", assinar(assinatura.segredo, corpo))
        try:
            with abridor(pedido, timeout=timeout_segundos) as resposta:
                status = int(resposta.status)
        except urllib.error.HTTPError as erro:
            ultimo = {
                "entregue": False,
                "status_http": erro.code,
                "motivo": "destino respondeu erro",
            }
            if erro.code < 500:
                return {**ultimo, "tentativas": tentativa}
        except (urllib.error.URLError, TimeoutError, OSError):
            ultimo = {"entregue": False, "motivo": "falha de rede ou tempo esgotado"}
        else:
            return {
                "entregue": 200 <= status < 300,
                "status_http": status,
                "tentativas": tentativa,
            }
        if tentativa < limite:
            dormir(ESPERA_BASE_SEGUNDOS * tentativa)
    return {**ultimo, "tentativas": limite}
