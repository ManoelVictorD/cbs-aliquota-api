"""Falha alto quando o frescor dos dados vence: regra velha não passa calada."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cbs_aliquota_api.core.dados import carregar_frescor, frescor_vencido  # noqa: E402

if __name__ == "__main__":
    frescor = carregar_frescor()
    print(f"frescor: atualizado em {frescor['atualizado_em']}, válido até {frescor['valido_ate']}")
    if frescor_vencido():
        print("FRESCOR VENCIDO: reconferir a norma da CBS e do IBS e atualizar data/frescor.json")
        raise SystemExit(1)
    print("frescor OK")
