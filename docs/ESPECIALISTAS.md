# Especialistas por disciplina do cbs-aliquota-api

Vereditos de 22/12/2026, numeração do ROSTER oficial de ESP-01 a
ESP-21. Departamento sem superfície é N/A declarado com o motivo,
nunca pulado. Push novo invalida o veredito afetado.

- ESP-01 Produto e requisitos: PASSA. Dor, persona, trabalho a
  fazer, North Star e guarda em `docs/PRODUTO.md`, com fonte e
  vigência declaradas.
- ESP-02 Arquitetura de software: PASSA. Núcleo puro em
  `src/cbs_aliquota_api/core` com API, CLI e demo finas por cima,
  decisão em `docs/architecture.md` e ADR 0001.
- ESP-03 UX, UI e design system: PASSA. Ficha pautada com carimbo
  de vigência, tokens versionados e objeto assinatura em
  `docs/DESIGN.md`; QA visual com baselines nos 3 tamanhos.
- ESP-04 Front-end: PASSA. Demo sem innerHTML, axe sem critical ou
  serious, foco visível, alvo de toque de 44 px e console
  silencioso.
- ESP-05 Back-end e API: PASSA. FastAPI com OpenAPI, ETag e cache,
  erro sem eco, limite de requisições, validação no servidor,
  webhook assinado e contêiner sem privilégio somente leitura.
- ESP-06 Dados e BI: PASSA. Regra com fonte, data e frescor de 30
  dias que reprova ao vencer, dicionário em
  `docs/DICIONARIO-DE-DADOS.md` e contrato de dados executável.
- ESP-07 Mobile e PWA: PASSA. Demo responsiva na matriz de 320 a
  1920 px sem rolagem horizontal; PWA instalável e share_target N/A
  justificados em `docs/MOBILE.md`.
- ESP-08 Desktop: N/A. Sem aplicativo desktop; API, CLI e demo web
  cobrem a superfície.
- ESP-09 IoT e embarcado: N/A. Sem firmware nem hardware.
- ESP-10 Cloud, DevOps e SRE: PASSA. Pages com uptime horário, SLO
  com alvo numérico e orçamento de erro em `docs/SLO.md`, rollback
  e runbook em `docs/`, workflows por SHA com actions.lock e drill
  de rollback exercitado no CI.
- ESP-11 Segurança ofensiva: PASSA. DAST ZAP contra a demo com
  gate de alerta alto e regras justificadas, fuzz de 6000 entradas
  e testes adversariais de SSRF no webhook.
- ESP-12 Segurança defensiva e AppSec: PASSA. CodeQL e Semgrep que
  reprova em severidade ERROR, pip-audit, revisão de dependências,
  Dependabot com cooldown e secret scanning com push protection.
- ESP-13 Privacidade, LGPD e governança: PASSA. Sem coleta e sem
  dado pessoal persistido, auditoria só com contagens, `PRIVACY.md`.
- ESP-14 QA e testes: PASSA. Unidade, integração, contrato, fuzz,
  mutação dirigida com quebra exigida e regressão visual versionada.
- ESP-15 Performance: PASSA. Orçamento executável em
  `scripts/perf_budget.py`, demo leve em gzip e núcleo com p95
  medido, fonte do sistema e zero imagem pesada na demo.
- ESP-16 Acessibilidade: PASSA. Pular para a consulta, foco
  visível, aria-busy no carregando e movimento reduzido respeitado.
- ESP-17 Código limpo e higiene: PASSA. Ruff, formatação e mypy que
  reprovam no CI, materiais sem travessão.
- ESP-18 Documentação e DX: PASSA. README com exemplo executável,
  matriz de testes, design, produto e dicionário de dados.
- ESP-19 Release e supply chain: PASSA. Release por tag com SBOM e
  atestação em `.github/workflows/release.yml`, actions por SHA com
  actions.lock, Socket e Scorecard.
- ESP-20 Observabilidade e incidente: PASSA. Uptime horário da
  demo, issue de alerta, security.txt publicado e `docs/RUNBOOK.md`.
- ESP-21 Dados, ML e IA Aplicada: N/A. Nenhum modelo ou inferência
  neste produto; a resposta é regra determinística com fonte
  oficial.
