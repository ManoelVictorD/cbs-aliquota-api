import pytest

from cbs_aliquota_api.core.aliquota import (
    ErroDeEntrada,
    consultar,
    entrada_de_dict,
    formatar_reais,
    mudancas_desde,
    para_decimal,
)

BASE = {
    "regime": "lucro_presumido",
    "documento": "nfe_55",
    "operacao": "padrao",
    "data_emissao": "2027-01-15",
    "valor_base": 1000,
}


def consulta(**mudancas):  # type: ignore[no-untyped-def]
    return consultar(entrada_de_dict({**BASE, **mudancas}))


def test_janeiro_2027_regra_geral() -> None:
    resultado = consulta()
    assert resultado["fase"] == "cobranca_2027"
    assert resultado["aliquota_cbs_percentual"] == 10.4
    assert resultado["aliquota_ibs_estadual_percentual"] == 0.05
    assert resultado["aliquota_ibs_municipal_percentual"] == 0.05
    assert resultado["aliquota_ibs_total_percentual"] == 0.1
    assert resultado["valor_cbs_centavos"] == 10400
    assert resultado["valor_ibs_centavos"] == 100
    assert resultado["valor_cbs"] == "R$ 104,00"
    assert resultado["destaque"]["obrigatorio"] is True
    assert resultado["destaque"]["desde"] == "2026-08-03"
    assert resultado["destaque"]["rejeicao_sefaz"] is None
    assert resultado["cobranca_cbs"] is True
    assert "61" in resultado["fundamento"]


def test_teste_2026_e_destaque() -> None:
    resultado = consulta(data_emissao="2026-11-20")
    assert resultado["fase"] == "teste_2026"
    assert resultado["aliquota_cbs_percentual"] == 0.9
    assert resultado["aliquota_ibs_total_percentual"] == 0.1
    assert resultado["aliquota_ibs_municipal_percentual"] == 0.0
    assert resultado["cobranca_cbs"] is False
    assert resultado["destaque"]["obrigatorio"] is True
    assert resultado["destaque"]["rejeicao_sefaz"] is False
    antes = consulta(data_emissao="2026-08-02")
    assert antes["destaque"]["obrigatorio"] is False
    no_dia = consulta(data_emissao="2026-08-03")
    assert no_dia["destaque"]["obrigatorio"] is True


def test_reducoes_e_administracao_publica() -> None:
    reduzida = consulta(operacao="reducao_60", valor_base=250)
    assert reduzida["aliquota_cbs_percentual"] == 4.16
    assert reduzida["aliquota_ibs_total_percentual"] == 0.04
    assert reduzida["valor_cbs_centavos"] == 1040
    assert consulta(operacao="reducao_30")["aliquota_cbs_percentual"] == 7.28
    assert consulta(operacao="aliquota_zero")["valor_cbs_centavos"] == 0
    assert consulta(operacao="cesta_basica")["aliquota_ibs_total_percentual"] == 0.0
    publica = consulta(operacao="administracao_publica")
    assert publica["aliquota_cbs_percentual"] == 6.2712
    assert publica["aliquota_ibs_total_percentual"] == 0.1
    teste_publica = consulta(operacao="administracao_publica", data_emissao="2026-10-01")
    assert teste_publica["aliquota_cbs_percentual"] == 0.9


def test_2028_cbs_null_e_2029_fora_do_recorte() -> None:
    resultado = consulta(data_emissao="2028-03-10")
    assert resultado["fase"] == "transicao_2028"
    assert resultado["aliquota_cbs_percentual"] is None
    assert resultado["valor_cbs_centavos"] is None
    assert resultado["aliquota_ibs_total_percentual"] == 0.1
    assert any("10,4%" in aviso for aviso in resultado["avisos"])
    futuro = consulta(data_emissao="2030-01-10")
    assert futuro["fase"] == "fora_do_recorte"
    assert futuro["aliquota_cbs_percentual"] is None
    assert futuro["cobranca_cbs"] is None


def test_antes_do_teste_simples_e_outro_documento() -> None:
    assert consulta(data_emissao="2025-12-31")["fase"] == "anterior_ao_teste"
    simples = consulta(regime="simples_nacional")
    assert simples["aliquota_cbs_percentual"] is None
    assert simples["destaque"]["obrigatorio"] is False
    assert consulta(regime="mei")["destaque"]["obrigatorio"] is False
    regular = consulta(regime="simples_regime_regular")
    assert regular["aliquota_cbs_percentual"] == 10.4
    nfse = consulta(documento="nfse")
    assert nfse["destaque"]["obrigatorio"] is None
    assert "Null" in nfse["destaque"]["observacao"]


def test_sem_valor_base_e_arredondamento() -> None:
    sem_valor = consultar(entrada_de_dict({k: v for k, v in BASE.items() if k != "valor_base"}))
    assert sem_valor["valor_cbs_centavos"] is None
    assert sem_valor["valor_cbs"] is None
    # 333,33 x 10,4% = 34,66632 -> 3467 centavos, metade para cima
    assert consulta(valor_base="333,33")["valor_cbs_centavos"] == 3467
    assert formatar_reais(123456) == "R$ 1.234,56"
    assert formatar_reais(None) is None


@pytest.mark.parametrize(
    "mudancas",
    [
        {"regime": "x"},
        {"documento": "x"},
        {"operacao": "x"},
        {"data_emissao": "15/01/2027"},
        {"data_emissao": "2019-01-01"},
        {"data_emissao": 20270115},
        {"valor_base": 0},
        {"valor_base": -5},
        {"valor_base": "abc"},
        {"valor_base": True},
        {"valor_base": [1]},
        {"valor_base": "1,234"},
        {"uf_destino": "mg"},
        {"campo_extra": 1},
    ],
)
def test_entrada_invalida(mudancas: dict) -> None:  # type: ignore[type-arg]
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict({**BASE, **mudancas})


def test_entrada_nao_objeto_e_decimal() -> None:
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict("texto")
    assert str(para_decimal("1.000,50", "valor_base")) == "1000.50"
    with pytest.raises(ErroDeEntrada):
        para_decimal(float("inf"), "valor_base")


def test_mudancas_desde() -> None:
    todas = mudancas_desde(None)
    assert len(todas["mudancas"]) == 4
    recentes = mudancas_desde("2026.12.11")
    assert [item["versao_dados"] for item in recentes["mudancas"]] == ["2027.01.01"]
    with pytest.raises(ErroDeEntrada):
        mudancas_desde("ontem")
