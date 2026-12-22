"""Carregamento e validação dos dados da regra e do frescor.

Dado sem fonte, sem data de conferência ou com alíquota divergente do
núcleo reprova na carga: a API não sobe com dado que não da para auditar.
"""

from __future__ import annotations

import json
import os
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from .aliquota import CBS_PADRAO_2027, CBS_REFERENCIA_2027, DESTAQUE_OBRIGATORIO_DESDE


def diretorio_dados() -> Path:
    configurado = os.environ.get("CBS_ALIQUOTA_DADOS")
    if configurado:
        return Path(configurado)
    return Path(__file__).resolve().parents[3] / "data"


def _ler_json(nome: str) -> dict[str, Any]:
    caminho = diretorio_dados() / nome
    with caminho.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, dict):
        raise ValueError(f"{nome}: objeto JSON obrigatório")
    return dados


def carregar_regra() -> dict[str, Any]:
    dados = _ler_json("regra-cbs-ibs.json")
    regra = dados.get("regra")
    if not isinstance(regra, dict):
        raise ValueError("regra-cbs-ibs.json: bloco regra obrigatório")
    if Decimal(str(regra.get("cbs_referencia_2027_percentual"))) != CBS_REFERENCIA_2027:
        raise ValueError("regra-cbs-ibs.json: referência da CBS diverge do núcleo")
    if Decimal(str(regra.get("cbs_padrao_2027_percentual"))) != CBS_PADRAO_2027:
        raise ValueError("regra-cbs-ibs.json: padrão da CBS diverge do núcleo")
    if regra.get("destaque_obrigatorio_desde") != DESTAQUE_OBRIGATORIO_DESDE.isoformat():
        raise ValueError("regra-cbs-ibs.json: início do destaque diverge do núcleo")
    fontes = dados.get("fontes")
    if not isinstance(fontes, list) or not fontes:
        raise ValueError("regra-cbs-ibs.json: fontes obrigatorias")
    for fonte in fontes:
        for campo in ("id", "nome", "assunto", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                raise ValueError(f"regra-cbs-ibs.json: fonte sem {campo}")
        date.fromisoformat(str(fonte["data_fonte"]))
        date.fromisoformat(str(fonte["data_conferencia"]))
    return dados


def carregar_frescor() -> dict[str, Any]:
    dados = _ler_json("frescor.json")
    atualizado = date.fromisoformat(str(dados["atualizado_em"]))
    validade = int(dados["validade_dias"])
    if validade <= 0:
        raise ValueError("frescor.json: validade_dias positiva obrigatória")
    dados["valido_ate"] = (atualizado + timedelta(days=validade)).isoformat()
    return dados


def frescor_vencido(hoje: date | None = None) -> bool:
    frescor = carregar_frescor()
    return (hoje or date.today()) > date.fromisoformat(str(frescor["valido_ate"]))
