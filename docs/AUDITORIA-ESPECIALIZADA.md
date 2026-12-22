# Auditoria especializada do cbs-aliquota-api

Vereditos de 22/12/2026 sobre a árvore de nascimento, cada um com a
evidência da própria disciplina. A cadeia referência, decisão e
evidência de design está em `docs/DESIGN.md`; nenhum departamento
pulado e nenhum veredito genérico.

- AUD-01 design e personalidade: PASSA. Identidade própria de ficha
  pautada com carimbo de vigência, tokens versionados em
  demo/styles.css, descritor em docs/interface-descriptor.json,
  detector de semelhança contra o modelo e os irmãos do lote abaixo
  de 0,70 registrado em docs/AUDITORIA-NASCIMENTO.md, sem paleta de
  consultoria e sem arquétipo repetido.
- AUD-02 layout visual: PASSA. Capturas desktop, tablet e mobile
  olhadas, zero sobreposição, corte ou overflow, baselines
  versionadas em tests/visual-baselines e QA visual verde nas 8
  larguras da matriz.
- AUD-03 UX e navegação: PASSA. Percurso exercido nos 3 tamanhos:
  exemplos prontos, consulta ao vivo, estados carregando, vazio fora
  do recorte e erro com recuperação, foco visível e alvo de toque
  de 44 px.
- AUD-04 acessibilidade e performance: PASSA. Axe sem violações
  critical ou serious nos 3 tamanhos, contraste conferido nos
  tokens, orçamento medido em scripts/perf_budget.py.
- AUD-05 front-end e código: PASSA. Console zero provado em
  scripts/console_check.py e no QA visual, innerHTML ausente por
  construção com textContent, sem monolito de interface, lint e
  tipos verdes.
- AUD-06 back-end, dados e segurança: PASSA. API FastAPI com
  validação estrita, erro sem eco, limite de requisições e de corpo,
  webhook com defesa contra SSRF e HMAC, contrato de dados
  executável, CodeQL, Semgrep, gitleaks e TruffleHog no CI.
- AUD-07 full-stack e contratos: PASSA. Mesmo núcleo na API, na CLI
  e na demo, contrato testado, OpenAPI publicado pela própria API e
  E2E da demo no console-check.
- AUD-08 arsenal aplicado: PASSA. Referências adotadas, adaptadas e
  rejeitadas com motivo em docs/DESIGN.md e arsenal de segurança nos
  workflows: Socket, ZAP, SBOM, Scorecard e actions.lock.
- AUD-09 cético independente: PASSA. Segunda verificação refez
  testes, cobertura, mutação, QA visual e leitura das capturas
  tentando refutar cada veredito, conferiu canário idêntico sem
  acessar a URL e resíduo do modelo zero.
