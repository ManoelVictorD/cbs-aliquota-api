"""ESP-14 (2026-12-25): tabela de decisao do destaque por regime e data.

Condicoes: regime geral ou sem destaque (simples_nacional e mei) e data
antes ou a partir de 2026-01-01. Colunas viaveis: regime geral em 2027
com destaque, simples e mei em 2027 sem destaque (aliquotas null com
aviso), regime geral antes da vigencia tratado pela regra do recorte.
Cobertura: colunas declaradas abaixo, sem inventar aliquota.
"""

from datetime import date
from decimal import Decimal

from cbs_aliquota_api.core.aliquota import Entrada, consultar


def _entrada(regime: str, data: date) -> Entrada:
    return Entrada(
        regime=regime,
        documento="nfe_55",
        operacao="padrao",
        data_emissao=data,
        valor_base=Decimal("1000"),
    )


def test_regime_geral_em_2027_tem_destaque() -> None:
    r = consultar(_entrada("lucro_presumido", date(2027, 1, 15)))
    assert r["aliquota_cbs_percentual"] is not None


def test_simples_e_mei_em_2027_sem_destaque_com_aviso() -> None:
    for regime in ("simples_nacional", "mei"):
        r = consultar(_entrada(regime, date(2027, 1, 15)))
        assert r["aliquota_cbs_percentual"] is None, regime
        assert any("sem destaque" in a.lower() for a in r["avisos"]), regime
