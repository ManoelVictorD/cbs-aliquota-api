# Especialistas por disciplina do cbs-aliquota-api

Vereditos de 22/12/2026, numeração do ROSTER oficial de ESP-01 a ESP-21, amarrados à árvore do HEAD publicado e revalidados em 22/12/2026 após a correção da auditoria recorrente. Cada veredito segue a cadeia referência, decisão e evidência: a referência é o critério da disciplina, a decisão é o que foi adotado neste produto e a evidência é o artefato ou teste executável citado na própria linha. Departamento sem superfície é N/A declarado com o motivo, nunca pulado. Push novo invalida o veredito afetado.

- ESP-01 Produto e requisitos: PASSA. Referência: dor real com persona e guarda; decisão e evidência em docs/PRODUTO.md, com fonte e vigência declaradas.
- ESP-02 Arquitetura de software: PASSA. Referência: núcleo puro com bordas finas; decisão em docs/architecture.md e ADR 0001; evidência em src/cbs_aliquota_api/core com API, CLI e demo por cima.
- ESP-03 UX, UI e design system: PASSA. Referência: identidade própria sem arquétipo repetido; decisão em docs/DESIGN.md com ficha pautada, carimbo de vigência e tokens versionados; evidência no QA visual com baselines nos 3 tamanhos.
- ESP-04 Front-end: PASSA. Referência: DOM seguro e console silencioso; evidência: demo sem innerHTML, axe sem critical ou serious, foco visível, alvo de toque de 44 px e console-check verde.
- ESP-05 Back-end e API: PASSA. Referência: OWASP API Security; decisão: FastAPI com OpenAPI, ETag e cache, erro sem eco, limite de requisições, campo extra proibido e validação no servidor; evidência em tests/test_adversario_api.py e webhook assinado com retry limitado em tests/test_falha_rede.py, contêiner sem privilégio somente leitura.
- ESP-06 Dados e BI: PASSA. Referência: dado com fonte, data e frescor; evidência: frescor de 30 dias que reprova ao vencer, dicionário em docs/DICIONARIO-DE-DADOS.md e contrato de dados executável.
- ESP-07 Mobile e PWA: PASSA. Referência: responsividade total na matriz de larguras; evidência: demo de 320 a 1920 px sem rolagem horizontal; PWA instalável e share_target N/A justificados em docs/MOBILE.md.
- ESP-08 Desktop: N/A. Sem aplicativo desktop; API, CLI e demo web cobrem a superfície.
- ESP-09 IoT e embarcado: N/A. Sem firmware nem hardware.
- ESP-10 Cloud, DevOps e SRE: PASSA. Referência: SLO com alvo e rollback exercitado; evidência: Pages com uptime horário, docs/SLO.md, rollback e runbook em docs/, workflows por SHA com actions.lock e drill de rollback no CI.
- ESP-11 Segurança ofensiva: PASSA. Referência: OWASP SSRF e API Security; evidência: DAST ZAP contra a demo com gate de alerta alto, fuzz de 6000 entradas e suíte adversária em tests/test_adversario_api.py com SSRF codificado recusado no registro.
- ESP-12 Segurança defensiva e AppSec: PASSA. Referência: análise estática e de dependências que reprova; evidência: CodeQL e Semgrep em severidade ERROR, pip-audit, revisão de dependências, Dependabot com cooldown e secret scanning com push protection.
- ESP-13 Privacidade, LGPD e governança: PASSA. Referência: minimização; evidência: sem coleta e sem dado pessoal persistido, auditoria só com contagens, PRIVACY.md.
- ESP-14 QA e testes: PASSA. Referência: matriz completa com falha de rede injetada; evidência: unidade, integração, contrato, fuzz, mutação dirigida com quebra exigida, regressão visual versionada, adversário de API e injeção de falha de rede com 97 testes e cobertura de branch de 96%.
- ESP-15 Performance: PASSA. Referência: orçamento medido; evidência: scripts/perf_budget.py executável, demo leve em gzip e núcleo com p95 medido, fonte do sistema e zero imagem pesada na demo.
- ESP-16 Acessibilidade: PASSA. Referência: WCAG AA; evidência: pular para a consulta, foco visível, aria-busy no carregando, movimento reduzido respeitado e axe sem violação crítica.
- ESP-17 Código limpo e higiene: PASSA. Referência: lint, formato e tipos que reprovam; evidência: Ruff, formatação e mypy verdes no CI, materiais sem travessão.
- ESP-18 Documentação e DX: PASSA. Referência: exemplo executável e matriz viva; evidência: README com exemplo, docs/MATRIZ-TESTES.md, design, produto e dicionário de dados.
- ESP-19 Release e supply chain: PASSA. Referência: SBOM e atestação por release; evidência: .github/workflows/release.yml, actions por SHA com actions.lock, Socket e Scorecard.
- ESP-20 Observabilidade e incidente: PASSA. Referência: uptime e runbook; evidência: uptime horário da demo, issue de alerta, security.txt publicado e docs/RUNBOOK.md.
- ESP-21 Dados, ML e IA Aplicada: PASSA em dados. `docs/DATASET-CARD.md` com fonte, vigência e frescor reprovando no CI; nenhum modelo ou inferência, a resposta é regra determinística com fonte oficial.

## Revalidacao ESP-15 a ESP-21 (22/12/2026, passada das 16:30)

Conferencia ao vivo sobre o HEAD 54e36eecd1 (arvore remota, workflows e
check-runs verdes), frente E do lote de 22/12. Correcao aplicada nesta
passada onde faltava, um commit por repo. Veredito sem prova nao conta:
cada linha cita o arquivo ou job conferido.

- ESP-15 Performance: PASSA. `scripts/perf_budget.py` executado no CI e job qualidade verde no HEAD, p95 do nucleo medido.
- ESP-16 Acessibilidade: PASSA. axe com tools-axe no CI, pular para a consulta, foco visivel e aria-busy.
- ESP-17 Codigo limpo e higiene: PASSA. ruff check, ruff format --check e mypy src no CI.
- ESP-18 Documentacao e DX: PASSA. README com exemplo executavel em
  bloco de codigo, SECURITY.md, CHANGELOG.md e CONTRIBUTING.md na raiz
  e `llms.txt` criado nesta passada na raiz do repositorio, com links
  para as paginas em Markdown (baseline A159).
- ESP-19 Release e supply chain: PASSA. `.github/workflows/release.yml` com SBOM SPDX e attestations write, job sbom verde e drill de rollback com RTO medido no CI.
- ESP-20 Observabilidade e incidente: PASSA. `.github/workflows/uptime.yml`, `docs/SLO.md`, `docs/RUNBOOK.md`, `docs/INCIDENT-RESPONSE.md` e security.txt publicado.
- ESP-21 Dados, ML e IA Aplicada: PASSA em dados: `docs/DATASET-CARD.md` com fonte, vigencia e frescor de 30 dias reprovando no CI; sem modelo nem inferencia, regra deterministica com fonte oficial.
