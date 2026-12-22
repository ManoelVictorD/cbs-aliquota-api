"""Contrato de dados da regra: forma, volume e domínio dos JSON versionados.

Equivalente executavel e sem dependência nova de um contrato de dados:
cada expectativa reprova alto no CI, com relatório em
reports/contrato-dados.json. Cobre data/regra-cbs-ibs.json e
data/frescor.json: campos obrigatórios, tipos, alíquotas coerentes
(referência menos desconto igual ao padrão), datas ISO, fontes com
data de fonte e de conferência, validade de frescor entre 1 e 90 dias.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _data_iso(valor: object) -> bool:
    if not isinstance(valor, str):
        return False
    try:
        date.fromisoformat(valor)
    except ValueError:
        return False
    return True


def validar(raiz: Path = RAIZ) -> list[str]:
    """Devolve a lista de violações do contrato de dados (vazia = passa)."""
    problemas: list[str] = []
    regra = json.loads((raiz / "data" / "regra-cbs-ibs.json").read_text(encoding="utf-8"))
    frescor = json.loads((raiz / "data" / "frescor.json").read_text(encoding="utf-8"))

    for campo in ("atualizado_em", "fontes", "regra", "versao_dados"):
        if campo not in regra:
            problemas.append(f"regra-cbs-ibs.json sem campo obrigatório: {campo}")
    if not _data_iso(regra.get("atualizado_em")):
        problemas.append("regra-cbs-ibs.json: atualizado_em não e data ISO")

    fontes = regra.get("fontes")
    if not isinstance(fontes, list) or not 1 <= len(fontes) <= 20:
        problemas.append("regra-cbs-ibs.json: fontes fora do volume esperado (1 a 20)")
        fontes = []
    for fonte in fontes:
        if not isinstance(fonte, dict):
            problemas.append("regra-cbs-ibs.json: fonte que não e objeto")
            continue
        for campo in ("id", "nome", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                problemas.append(f"fonte {fonte.get('id', '?')} sem {campo}")
        for campo in ("data_fonte", "data_conferencia"):
            if fonte.get(campo) and not _data_iso(fonte[campo]):
                problemas.append(f"fonte {fonte.get('id', '?')}: {campo} não e data ISO")

    bloco = regra.get("regra", {})
    referência = bloco.get("cbs_referencia_2027_percentual")
    desconto = bloco.get("reducao_cbs_2027_2028_pontos")
    padrão = bloco.get("cbs_padrao_2027_percentual")
    for nome, valor in (
        ("referência CBS 2027", referência),
        ("desconto CBS", desconto),
        ("padrão CBS 2027", padrão),
    ):
        if not isinstance(valor, (int, float)) or isinstance(valor, bool) or valor < 0:
            problemas.append(f"alíquota {nome} não e número não negativo: {valor!r}")
    if all(isinstance(v, (int, float)) for v in (referência, desconto, padrão)):
        if abs((referência - desconto) - padrão) > 1e-9:
            problemas.append("padrão CBS 2027 deveria ser referência menos desconto")
    ibs_estadual = bloco.get("ibs_estadual_2027_2028_percentual")
    ibs_municipal = bloco.get("ibs_municipal_2027_2028_percentual")
    if ibs_estadual != 0.05 or ibs_municipal != 0.05:
        problemas.append("IBS 2027 e 2028 deveria ser 0,05 estadual e 0,05 municipal")
    for campo in ("destaque_obrigatorio_desde", "cobranca_cbs_desde"):
        if not _data_iso(bloco.get(campo)):
            problemas.append(f"regra.{campo} não e data ISO")

    if not _data_iso(frescor.get("atualizado_em")):
        problemas.append("frescor.json: atualizado_em não e data ISO")
    validade = frescor.get("validade_dias")
    if not isinstance(validade, int) or not 1 <= validade <= 90:
        problemas.append(f"frescor.json: validade_dias fora de 1 a 90: {validade!r}")
    if not frescor.get("fonte"):
        problemas.append("frescor.json sem fonte declarada")
    return problemas


def main() -> int:
    problemas = validar()
    destino = RAIZ / "reports"
    destino.mkdir(parents=True, exist_ok=True)
    relatório = {"contrato_de_dados": "cbs-aliquota-api", "violações": problemas}
    (destino / "contrato-dados.json").write_text(
        json.dumps(relatório, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if problemas:
        print("CONTRATO DE DADOS REPROVADO:")
        for problema in problemas:
            print(" -", problema)
        return 1
    print("contrato de dados OK: forma, volume e domínio dos JSON da regra")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
