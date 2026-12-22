# Arquitetura

Três camadas, dependência só para dentro:

- Núcleo em `src/cbs_aliquota_api/core/`: regra de alíquota e destaque, dados com fonte e frescor, webhook com defesa contra SSRF e cache com validade. Sem dependência de HTTP, testável isolado.
- Adaptadores: API FastAPI em `app.py`, CLI em `cli.py` e demo estática em `demo/`, todos sobre o mesmo núcleo ou espelho dele com contrato testado.
- Dados versionados em `data/`: regra e frescor em JSON, validados na carga contra o núcleo. Dado divergente reprova a subida.

Sem banco e sem estado persistido: assinaturas de webhook e cache vivem em memória do processo local, com o limite declarado na documentação. Auditoria só com contagens por rota e status.
