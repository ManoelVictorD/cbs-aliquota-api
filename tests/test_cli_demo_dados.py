import io
import json
import subprocess
import time
from datetime import date
from pathlib import Path

import pytest

from cbs_aliquota_api.cli import main
from cbs_aliquota_api.config import Config
from cbs_aliquota_api.core import dados as modulo_dados
from cbs_aliquota_api.core.aliquota import consultar, entrada_de_dict
from cbs_aliquota_api.core.dados import carregar_frescor, carregar_regra, frescor_vencido

RAIZ = Path(__file__).resolve().parents[1]
CORPO = {
    "regime": "lucro_presumido",
    "documento": "nfe_55",
    "operacao": "padrao",
    "data_emissao": "2027-01-15",
    "valor_base": 1000,
}


def test_cli_consultar_flags_arquivo_e_stdin(tmp_path: Path, capsys, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    assert (
        main(
            [
                "consultar",
                "--regime",
                "lucro_presumido",
                "--documento",
                "nfe_55",
                "--operacao",
                "padrao",
                "--data-emissao",
                "2027-01-15",
                "--valor-base",
                "1000",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["valor_cbs_centavos"] == 10400
    entrada = tmp_path / "entrada.json"
    entrada.write_text(json.dumps(CORPO), encoding="utf-8")
    assert main(["consultar", "--entrada", str(entrada)]) == 0
    capsys.readouterr()
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(CORPO)))
    assert main(["consultar"]) == 0
    capsys.readouterr()
    monkeypatch.setattr("sys.stdin", io.StringIO("não-json"))
    assert main(["consultar"]) == 2
    capsys.readouterr()
    assert main(["mudancas", "--desde", "2026.12.11"]) == 0
    assert len(json.loads(capsys.readouterr().out)["mudancas"]) == 1
    assert main(["regra"]) == 0
    capsys.readouterr()
    assert main(["fontes"]) == 0
    capsys.readouterr()


def test_dados_frescor_e_config(monkeypatch: pytest.MonkeyPatch) -> None:
    dados = carregar_regra()
    assert dados["regra"]["cbs_padrao_2027_percentual"] == 10.4
    assert all(fonte["fonte"] and fonte["data_conferencia"] for fonte in dados["fontes"])
    frescor = carregar_frescor()
    assert frescor["valido_ate"] == "2027-01-21"
    assert frescor_vencido(date(2027, 1, 21)) is False
    assert frescor_vencido(date(2027, 1, 22)) is True
    monkeypatch.setenv("CBS_ALIQUOTA_PORTA", "9000")
    assert Config.do_ambiente().porta == 9000
    monkeypatch.setenv("CBS_ALIQUOTA_PORTA", "abc")
    with pytest.raises(ValueError):
        Config.do_ambiente()
    monkeypatch.setenv("CBS_ALIQUOTA_PORTA", "70000")
    with pytest.raises(ValueError):
        Config.do_ambiente()


def test_dados_invalidos_reprovam(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "regra-cbs-ibs.json").write_text(
        '{"regra": {"cbs_referencia_2027_percentual": 9}}', encoding="utf-8"
    )
    monkeypatch.setenv("CBS_ALIQUOTA_DADOS", str(tmp_path))
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
    (tmp_path / "frescor.json").write_text(
        '{"atualizado_em": "2026-12-22", "validade_dias": 0}', encoding="utf-8"
    )
    with pytest.raises(ValueError):
        modulo_dados.carregar_frescor()


def test_contrato_demo_igual_api() -> None:
    casos = [
        CORPO,
        {**CORPO, "data_emissao": "2026-11-20"},
        {**CORPO, "operacao": "reducao_60", "documento": "nfce_65", "valor_base": 250},
        {**CORPO, "regime": "simples_nacional"},
        {**CORPO, "data_emissao": "2028-03-10"},
        {**CORPO, "operacao": "administracao_publica"},
    ]
    script = (
        "const {consultar}=require(process.argv[1]);"
        "const casos=JSON.parse(process.argv[2]);"
        "console.log(JSON.stringify(casos.map(c=>consultar({regime:c.regime,"
        "documento:c.documento,operacao:c.operacao,dataEmissao:c.data_emissao,"
        "valorBaseCentavos:Math.round(c.valor_base*100)}))));"
    )
    processo = subprocess.run(
        ["node", "-e", script, str(RAIZ / "demo" / "app.js"), json.dumps(casos)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    demo = json.loads(processo.stdout)
    for caso, resultado_demo in zip(casos, demo, strict=True):
        esperado = consultar(entrada_de_dict(caso))
        for campo in (
            "fase",
            "aliquota_cbs_percentual",
            "aliquota_ibs_total_percentual",
            "valor_cbs_centavos",
            "valor_ibs_centavos",
        ):
            assert resultado_demo[campo] == esperado[campo], (caso, campo)
        assert resultado_demo["destaque"]["obrigatorio"] == esperado["destaque"]["obrigatorio"]


def test_snapshot_janeiro_2027() -> None:
    esperado = json.loads(
        (RAIZ / "tests" / "snapshots" / "janeiro-2027.json").read_text(encoding="utf-8")
    )
    resultado = consultar(entrada_de_dict(CORPO))
    for campo, valor in esperado.items():
        assert resultado[campo] == valor


def test_sem_residuo_nem_travessao_nos_materiais() -> None:
    proibidos = ["limite" + "-pix", "limite" + "_pix", "resolucao" + "-639", chr(8212)]
    for caminho in RAIZ.rglob("*"):
        if caminho.is_file() and caminho.suffix in {
            ".md",
            ".py",
            ".js",
            ".html",
            ".css",
            ".json",
            ".yml",
        }:
            if any(p in str(caminho) for p in ("visual-baselines", "node_modules", "reports")):
                continue
            texto = caminho.read_text(encoding="utf-8", errors="ignore").lower()
            for termo in proibidos:
                assert termo not in texto, f"{termo} em {caminho.relative_to(RAIZ)}"


def test_performance_nucleo_e_mutacao_configurada() -> None:
    entrada = entrada_de_dict(CORPO)
    início = time.perf_counter()
    for _ in range(500):
        consultar(entrada)
    assert (time.perf_counter() - início) * 1000 / 500 < 50
    config = json.loads((RAIZ / "mutation.config.json").read_text(encoding="utf-8"))
    assert config["break"] >= 80
    assert config["mutantes"]


def test_demo_ids_referenciados_existem_e_rotas_sem_acento() -> None:
    import re

    html = (RAIZ / "demo" / "index.html").read_text(encoding="utf-8")
    js = (RAIZ / "demo" / "app.js").read_text(encoding="utf-8")
    ids_html = set(re.findall(r'id="([^"]+)"', html))
    referenciados = set(re.findall(r'\$\("([^"]+)"\)', js))
    assert referenciados <= ids_html, referenciados - ids_html
    assert all(identificador.isascii() for identificador in ids_html)
    assert "/v1/alíquota" not in html and "/v1/mudanças" not in html
    assert "/v1/aliquota" in html and "/v1/mudancas" in html
