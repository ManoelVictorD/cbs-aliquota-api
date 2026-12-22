"""Mutacao dirigida: cada mutante precisa quebrar a bateria de expectativas."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BATERIA = """
import sys
sys.path.insert(0, sys.argv[1])
from cbs_aliquota_api.core.aliquota import consultar, entrada_de_dict
base = {"regime": "lucro_presumido", "documento": "nfe_55", "operacao": "padrao",
        "data_emissao": "2027-01-15", "valor_base": 1000}
r = consultar(entrada_de_dict(base))
assert r["aliquota_cbs_percentual"] == 10.4, r
assert r["aliquota_ibs_total_percentual"] == 0.1, r
assert r["valor_cbs_centavos"] == 10400, r
assert r["destaque"]["obrigatorio"] is True, r
reduzida = consultar(entrada_de_dict({**base, "operacao": "reducao_60"}))
assert reduzida["aliquota_cbs_percentual"] == 4.16, reduzida
teste = consultar(entrada_de_dict({**base, "data_emissao": "2026-11-20"}))
assert teste["aliquota_cbs_percentual"] == 0.9, teste
assert teste["destaque"]["obrigatorio"] is True, teste
print("bateria OK")
"""


def rodar_bateria(src: Path) -> bool:
    processo = subprocess.run(
        [sys.executable, "-c", BATERIA, str(src)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return processo.returncode == 0


def main() -> int:
    config = json.loads((RAIZ / "mutation.config.json").read_text(encoding="utf-8"))
    if not rodar_bateria(RAIZ / "src"):
        print("bateria falha no código original: mutação sem sentido")
        return 1
    mortos = 0
    for mutante in config["mutantes"]:
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp)
            shutil.copytree(RAIZ / "src", destino / "src")
            shutil.copytree(RAIZ / "data", destino / "data")
            arquivo = destino / mutante["arquivo"]
            texto = arquivo.read_text(encoding="utf-8")
            if mutante["de"] not in texto:
                print(f"mutante {mutante['nome']}: alvo não encontrado")
                return 1
            arquivo.write_text(texto.replace(mutante["de"], mutante["para"], 1), encoding="utf-8")
            if rodar_bateria(destino / "src"):
                print(f"mutante SOBREVIVEU: {mutante['nome']}")
            else:
                mortos += 1
                print(f"mutante morto: {mutante['nome']}")
    total = len(config["mutantes"])
    placar = round(100 * mortos / total)
    print(f"mutação: {mortos}/{total} mortos, placar {placar}, break {config['break']}")
    return 0 if placar >= config["break"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
