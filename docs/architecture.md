# Arquitetura

Três camadas, dependência só para dentro:

- Núcleo em `src/cbs_aliquota_api/core/`: regra de alíquota e destaque, dados com fonte e frescor, webhook com defesa contra SSRF e cache com validade. Sem dependência de HTTP, testável isolado.
- Adaptadores: API FastAPI em `app.py`, CLI em `cli.py` e demo estática em `demo/`, todos sobre o mesmo núcleo ou espelho dele com contrato testado.
- Dados versionados em `data/`: regra e frescor em JSON, validados na carga contra o núcleo. Dado divergente reprova a subida.

Sem banco e sem estado persistido: assinaturas de webhook e cache vivem em memória do processo local, com o limite declarado na documentação. Auditoria só com contagens por rota e status.

## Passada ESP-01 a ESP-07 de 2026-12-23, arquitetura (ESP-02)

Mapa de contextos delimitados (Fowler e Evans): Contextos delimitados: Regra (aliquota, destaque, vigencia e fonte; linguagem: recorte, fundamento), Consulta (API, CLI e demo sobre o mesmo nucleo; linguagem: resposta, nulo com motivo), Mudanca (webhook assinado e auditoria por contagem; linguagem: assinatura, disparo). Regra nao conhece HTTP, Consulta traduz sem recalcular, Mudanca observa a Regra sem escrever nela. Termo que muda de sentido: vigencia, que na Regra e o periodo da norma e na Consulta e o periodo da resposta em cache.

Topologia de times (Skelton e Pais): um unico time alinhado ao fluxo do produto, dono de todos os contextos, sem time de plataforma nem de subsistema complicado nesta escala; interacao por colaboracao dentro do time e servico apenas onde ha contrato testado. Carga cognitiva avaliada: contextos nomeados acima sao o limite do que o time precisa segurar.

CQRS: N/A justificado sem assimetria de leitura e escrita que pague modelo separado; leitura e escrita usam o mesmo nucleo e a mesma definicao. Feature toggles: N/A sem lancamento gradual de funcionalidade para publico; mudanca entra versionada com teste. Saga e inbox: N/A sem transacao distribuida entre servicos.
