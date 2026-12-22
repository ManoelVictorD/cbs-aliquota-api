"""Cache em memória com validade curta para respostas da regra.

A regra muda por norma, não por segundo: cache de 300 segundos com
ETag forte reduz carga sem esconder mudança, e a versão dos dados vai
em toda resposta para quem chama decidir se aceita a copia.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import Any


class CacheTTL:
    def __init__(self, validade_segundos: float = 300.0) -> None:
        self.validade = validade_segundos
        self._itens: dict[str, tuple[float, Any]] = {}
        self._trava = threading.Lock()
        self.acertos = 0
        self.falhas = 0

    def obter_ou_calcular(self, chave: str, calcular: Callable[[], Any]) -> Any:
        agora = time.monotonic()
        with self._trava:
            item = self._itens.get(chave)
            if item is not None and agora - item[0] < self.validade:
                self.acertos += 1
                return item[1]
            self.falhas += 1
        valor = calcular()
        with self._trava:
            self._itens[chave] = (time.monotonic(), valor)
        return valor

    def resumo(self) -> dict[str, Any]:
        with self._trava:
            return {
                "validade_segundos": self.validade,
                "chaves": len(self._itens),
                "acertos": self.acertos,
                "falhas": self.falhas,
            }
