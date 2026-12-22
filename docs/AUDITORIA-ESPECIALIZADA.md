# Auditoria especializada do cbs-aliquota-api

Vereditos de 22/12/2026 sobre a árvore publicada, cada um com a evidência da própria disciplina na mesma linha do veredito. Revalidados em 22/12/2026 após a correção da auditoria recorrente: suíte adversária da API, injeção de falha de rede com retry limitado e fechamento de SSRF codificado, campo extra e booleano disfarçado de valor. Nenhum departamento pulado e nenhum veredito genérico.

- AUD-01 design e personalidade: PASSA. Evidência: identidade própria de ficha pautada com carimbo de vigência, tokens versionados em demo/styles.css, descritor em docs/interface-descriptor.json, detector de semelhança contra o modelo e os irmãos do lote abaixo de 0,70 registrado em docs/AUDITORIA-NASCIMENTO.md, sem paleta de consultoria e sem arquétipo repetido.
- AUD-02 layout visual: PASSA. Evidência: capturas desktop, tablet e mobile olhadas, zero sobreposição, corte ou overflow, baselines versionadas em tests/visual-baselines e QA visual verde nas 8 larguras da matriz.
- AUD-03 UX e navegação: PASSA. Evidência: percurso exercitado nos 3 tamanhos com exemplos prontos, consulta ao vivo, estados carregando, vazio fora do recorte e erro com recuperação, foco visível e alvo de toque de 44 px.
- AUD-04 acessibilidade e performance: PASSA. Evidência: axe sem violações critical ou serious nos 3 tamanhos, contraste conferido nos tokens e orçamento de performance medido em scripts/perf_budget.py.
- AUD-05 front-end e código: PASSA. Evidência: console zero provado em scripts/console_check.py e no QA visual, innerHTML ausente por construção com textContent, sem monolito de interface, lint e typecheck verdes no CI.
- AUD-06 back-end, API, dados e segurança: PASSA. Evidência: suíte adversária executável em tests/test_adversario_api.py contra a API real (injeção, XSS sem eco, SSRF codificado em decimal, hex e octal recusado no registro, CRLF, corpo gigante e malformado, método trocado, campo extra e booleano como valor recusados, limite de requisições com Retry-After), validação estrita no servidor, erro sem eco, webhook com defesa contra SSRF e HMAC, entrega com retry limitado e degradação visível provada por injeção de falha de rede em tests/test_falha_rede.py, contrato de dados executável e CodeQL, Semgrep, gitleaks e TruffleHog no CI.
- AUD-07 full-stack e contratos: PASSA. Evidência: mesmo núcleo na API, na CLI e na demo com contrato testado ponta a ponta, OpenAPI publicado pela própria API, webhook exercitado e E2E da demo no console-check.
- AUD-08 arsenal aplicado: PASSA. Evidência: cadeia de referência, decisão e evidência registrada abaixo e em docs/DESIGN.md, com referências adotadas, adaptadas e rejeitadas com motivo, e arsenal de segurança nos workflows com Socket, ZAP, SBOM, Scorecard e actions.lock.
- AUD-09 cético independente: PASSA. Evidência: segunda verificação refez testes, cobertura, mutação, QA visual e leitura das capturas tentando refutar cada veredito, conferiu canário idêntico sem acessar a URL e resíduo do modelo zero; a correção de 22/12 refez a suíte completa com 97 testes e cobertura de branch de 96%.

## Matriz de cobertura do estudo aplicado

Cadeia referência, decisão e evidência de cada item contemplado nesta correção; item sem superfície é declarado, nunca pulado.

| Item contemplado | Referência | Decisão | Evidência |
| --- | --- | --- | --- |
| Falha de rede na entrega do webhook | Baseline A132 e fila dos 694, injeção de falha com toxiproxy ou equivalente gratuito | Proxy TCP local só com biblioteca padrão, toxics de latência, corte e timeout, retry com limite de 3 tentativas e espera crescente, degradação visível no resultado | tests/test_falha_rede.py com socket de verdade no CI, tentativas e motivo conferidos |
| SSRF codificado no webhook | OWASP SSRF Prevention Cheat Sheet, formas numéricas de IP | Recusar host só numérico que não é IP literal válido, controle e espaço na URL, sublinhado e percentual no host, já no registro | tests/test_adversario_api.py com decimal, hex, octal, IPv6 mapeado e metadados de nuvem |
| Entrada adversária na API | OWASP API Security, validação estrita e erro sem eco | Campo extra proibido nos modelos, booleano recusado como valor, 4xx sem eco do payload | tests/test_adversario_api.py, 97 testes verdes e cobertura de branch de 96% |
| Entrega sem travar a API | FastAPI, trabalho síncrono de rede fora do event loop | Disparo do webhook em threadpool com retry limitado | src/cbs_aliquota_api/app.py e testes de disparo verdes |
| Design e identidade | Referências criativas obrigatórias e docs/DESIGN.md | Identidade de ficha pautada mantida, sem arquétipo repetido | Capturas e baselines em tests/visual-baselines, detector de semelhança registrado |
