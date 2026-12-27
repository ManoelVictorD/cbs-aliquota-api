"""Fuzz do parser de entrada: lixo nunca vira exceção fora do contrato."""

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cbs_aliquota_api.core.aliquota import ErroDeEntrada, consultar, entrada_de_dict  # noqa: E402
from cbs_aliquota_api.core.webhook import validar_url_webhook  # noqa: E402


def exercitar(dados: object) -> None:
    try:
        consultar(entrada_de_dict(dados))
    except ErroDeEntrada:
        pass  # recusa prevista do contrato: entrada invalida nao pode virar outra excecao
    try:
        validar_url_webhook(dados)
    except ErroDeEntrada:
        pass  # idem para a URL de webhook: so ErroDeEntrada e aceitavel aqui


def main() -> int:
    rng = random.Random(20261222)
    valores = [
        None,
        True,
        0,
        -1,
        1.5,
        "abc",
        "1000,50",
        [],
        {},
        "2027-01-15",
        10**20,
        "https://exemplo.com.br/h",
        "https://127.0.0.1/h",
    ]
    for _ in range(3000):
        corpo = {
            "regime": rng.choice(["lucro_real", "simples_nacional", "x", None]),
            "documento": rng.choice(["nfe_55", "nfse", "x", None]),
            "operacao": rng.choice(["padrao", "reducao_60", "x", None]),
            "data_emissao": rng.choice(valores),
            "valor_base": rng.choice(valores),
            "uf_destino": rng.choice(["MG", "mg", None, 12]),
        }
        exercitar(corpo)
        exercitar(json.loads(json.dumps(corpo, default=str)))
    print("fuzz OK: 6000 entradas, nenhuma exceção fora do contrato")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
