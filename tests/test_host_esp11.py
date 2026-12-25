"""ESP-11 (2026-12-25): injecao no cabecalho Host (OWASP WSTG-INPV-17).

Host forjado nao pode ser refletido no corpo nem nos cabecalhos, nem
mudar o status da rota publica de saude e da regra em cache.
"""

from fastapi.testclient import TestClient

from cbs_aliquota_api.app import criar_app
from cbs_aliquota_api.config import Config


def test_host_forjado_nao_e_refletido() -> None:
    api = TestClient(criar_app(Config(limite_requisicoes_minuto=1000)))
    for rota in ("/health", "/v1/regra"):
        normal = api.get(rota)
        forjado = api.get(rota, headers={"host": "host-forjado.example"})
        assert forjado.status_code == normal.status_code, rota
        assert "host-forjado.example" not in forjado.text, rota
        assert "host-forjado.example" not in str(forjado.headers), rota
