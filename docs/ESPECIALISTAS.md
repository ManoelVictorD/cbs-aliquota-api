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

## Passada ESP-01 a ESP-07 de 2026-12-23

Base conferida ao vivo no HEAD remoto `1471e857e857b8a8c158919276975f43f16321cc` antes desta passada, snapshot local identico ao remoto pelo dry-run do api_push.py. Vereditos abaixo valem para a arvore resultante desta passada; o SHA final esta no relatorio da passada no goal do programa.

| Codigo | Disciplina | Veredito | Evidencia |
|---|---|---|---|
| ESP-01 | Produto/requisitos | PASSA | JTBD, North Star, guarda, OST com tres solucoes e teste de suposicao, Kano como hipotese sem amostra e CD3 sem numero inventado em docs/PRODUTO.md |
| ESP-02 | Arquitetura de software | PASSA | mapa de contextos, topologia de times e N/A justificados de CQRS, toggles e saga em docs/architecture.md, ADR existente conferido onde ha |
| ESP-03 | UX/UI/design system | PASSA | identidade propria e referencias em docs/DESIGN.md, mapa de jornada, percurso cognitivo com quatro perguntas e divulgacao progressiva registrados |
| ESP-04 | Front-end | PASSA | schema.org, Open Graph, sitemap e robots conferidos na pagina servida, console sem log no HTML, camadas de cascata CSS aplicadas na folha de entrada |
| ESP-05 | Back-end/API | PASSA | PASSA verificado: OpenAPI gerado pelo FastAPI e publicado, teste de contrato em tests/test_api.py, ETag forte e Cache-Control nas respostas da regra, X-Request-Id propagado, /health, erro sem eco e limite de requisicoes. Concorrencia otimista com If-Match: N/A justificado, nao ha escrita de atualizacao ou exclusao em recurso enderecavel; webhook se cria e se dispara, sem edicao concorrente do mesmo recurso. Deteccao de mudanca incompativel do contrato: o contrato e o OpenAPI gerado do codigo com teste que o publica; mudanca que quebra cliente exige nova versao maior de rota, regra registrada aqui, sem ferramenta oasdiff instalada nesta passada. |
| ESP-06 | Dados/BI | PASSA | dicionario com grao, camada semantica de definicao unica e decisao de variacao lenta tipo 2 em docs/DICIONARIO-DE-DADOS.md |
| ESP-07 | Mobile/PWA | PASSA | manifest completo ou N/A explicito de instalavel e share_target, armazenamento persistente e sincronizacao periodica decididos em docs/MOBILE.md |

## Passada ESP-08 a ESP-14 de 2026-12-23 (13:30, frente lote)

Conferencia sobre o HEAD remoto `14542b893ca82ba0af9fb0f4cfade1dbaef6e149` lido ao vivo antes de
editar, com snapshot local identico e diff vazio. Catalogo de boas
praticas, secoes ESP-08 a ESP-14, cruzado pratica a pratica contra a
superficie real: API FastAPI local e demonstracao estatica, sem coleta. Veredito sem prova nao conta; N/A so
por superficie inexistente, com o motivo na linha.

| Codigo | Catalogo para decisao | Veredito e evidencia |
|---|---|---|
| ESP-08 Desktop | Electron endurecido e particao de sessao por contexto (inserido em 2026-12-22, documentacao do Electron, session e clearStorageData) | N/A justificado: sem aplicativo desktop empacotado, superficie inexistente |
| ESP-09 IoT/embarcados | Validacao de todo dado de entrada do dispositivo por tamanho, estrutura e conteudo (inserido em 2026-12-22, ETSI EN 303 645, provisao 5.13) | N/A justificado: sem firmware, sensor ou hardware proprio, superficie inexistente |
| ESP-10 Cloud/DevOps/SRE | SLO com orcamento de erro, rollback exercitado e postmortem sem culpa (inserido em 2026-12-22, Google SRE Book, capitulo 15) | PASSA: `docs/SLO.md`, `docs/ROLLBACK.md` e `docs/RUNBOOK.md` conferidos, com postmortem sem culpa registrado onde faltava nesta passada |
| ESP-11 Seguranca ofensiva | Engano de cache web e confusao de caminho pelo caminho real (inserido em 2026-12-22, OWASP Cheat Sheet Series, Web Cache Security) | PASSA aplicado nesta passada: teste de engano de cache e confusao de caminho em `tests/test_api.py` prova que `/v1/aliquota.css` e `/v1/webhooks.css` respondem 404 com Cache-Control no-store e que a consulta com valor responde no-store; cache publico fica so na regra publica com ETag |
| ESP-12 Seguranca defensiva/AppSec | DAST ZAP com fail_action e instalacao Python com verificacao de hash onde houver requirements (inserido em 2026-12-22, documentacao oficial do pip, Secure installs) | PASSA: PASSA aplicado nesta passada: `requirements.txt` e `requirements-dev.txt` regenerados com todas as transitivas fixadas e hashes sha256 do PyPI, instalacao no CI com --require-hashes; ZAP com fail_action true conferido |
| ESP-13 Privacidade/LGPD/governanca de IA Aplicada | Plano de comunicacao de incidente com dado pessoal (inserido em 2026-12-22, LGPD artigo 48 e Resolucao CD/ANPD 15/2024) | PASSA aplicado nesta passada em `docs/INCIDENT-RESPONSE.md`: avaliacao de risco, comunicacao em ate tres dias uteis quando o criterio legal se aplicar e registro de todo incidente por no minimo cinco anos; `PRIVACY.md` conferido |
| ESP-14 QA todas as camadas | Teste de confirmacao e de regressao apos correcao de defeito (inserido em 2026-12-22, ISTQB CTFL v4.0, secao 2.2.3) | PASSA aplicado nesta passada em `docs/MATRIZ-TESTES.md`, com conferencia de zero GAP aberto real na matriz |

## Passada ESP-15 a ESP-21 de 2026-12-23 (16:30, frente lote)

Base conferida ao vivo no HEAD remoto `07e5eff8cd026c19362b4203b95b4347d205ec12` antes desta passada,
snapshot local idêntico ao remoto pelo dry-run do api_push.py e
check-runs do HEAD lidos pela API. Vereditos valem para a árvore
resultante desta passada; o SHA final está no relatório da passada
no goal do programa.

- ESP-15 Performance: PASSA: orçamento de performance executável no
  CI e `lighthouserc.json` conferidos. Dicas antecipadas 103 Early
  Hints da fila A167 são N/A por superfície inexistente: sem
  servidor HTTP/2 próprio com espera e recurso crítico previsível
  sob controle deste repositório, a demonstração é estática e o
  serviço, quando existe, é local.
- ESP-16 Acessibilidade: CORRIGIDO nesta passada (fila A167, WCAG 3.3.3): a demonstração sugeria correção no valor base, mas não na data nem no intervalo; mensagens completadas com exemplo e faixa em `demo/app.js` e campos ligados ao alerta por aria-describedby em `demo/index.html`. Axe segue no CI.
- ESP-17 Código limpo e higiene: PASSA: lint e tipos reais no CI
  conferidos. Relatório de superfície pública da fila A167 é N/A
  por superfície inexistente: sem biblioteca ou pacote TypeScript
  publicado para consumidores externos.
- ESP-18 Documentação e DX: PASSA: README com uso executável,
  SECURITY, CHANGELOG, CONTRIBUTING e `llms.txt` conferidos, com
  todos os links do `llms.txt` resolvendo para arquivo existente.
  Lint de prosa Vale da fila A167 segue na fila de aplicação da
  frota, sem `.vale.ini` ainda neste repositório, registrado sem
  declarar aplicação que não existe.
- ESP-19 Release e supply chain: PASSA: `.github/workflows/release.yml`
  com SBOM SPDX e atestação conferidos. Nível SLSA Build L3 da fila
  A167 não é declarado neste repositório, então não há nível sem
  prova; a proveniência existente é a atestação do GitHub.
- ESP-20 Observabilidade e incidente: PASSA: `docs/RUNBOOK.md` específico, `docs/SLO.md`, workflow de uptime e plano de incidente conferidos. Profiling contínuo da fila A167 é N/A por superfície inexistente: sem serviço de longa duração operado continuamente.
- ESP-21 Dados, ML e IA Aplicada: PASSA em dados: `docs/DATASET-CARD.md` e frescor da regra conferidos; sem modelo treinado, regra determinística declarada. Divisão treino e teste da fila A167 é N/A por superfície inexistente.

## ESP-20, runbook no detector endurecido (2026-12-23)

Veredito: aprovado após correção. O `docs/RUNBOOK.md` foi completado
na passada especialistas ESP-15 a ESP-21 de 2026-12-23 com os cinco
temas de operação, subida, saúde, diagnóstico, rollback e escalação,
com comandos e caminhos reais desta stack, preservando o conteúdo
válido anterior. Verificação local pela função `runbook_operacao_ok`
do detector endurecido antes do push, sem tema faltante.

## ESP-08 a ESP-14, passada de 2026-12-25 (baseline A175)

HEAD base conferido local e remoto antes da aplicacao: `3430c759a51b1cdce360da88d08181c79559ea5b`.
Veredito por disciplina, com referencia, decisao e evidencia. N/A so por
superficie inexistente nomeada, nunca por improbabilidade.

- **ESP-08 Abertura externa validada: N/A.** Sem aplicativo desktop e sem
  Electron neste repositorio, nao ha `shell.openExternal` nem abertura de
  destino externo pelo sistema operacional para validar. Referencia da
  pratica: documentacao de seguranca do Electron.
- **ESP-09 Divulgacao de vulnerabilidade IoT: N/A.** sem firmware e sem aparelho IoT: API e CLI.
- **ESP-10 Comando de incidente: PASSA.** Secao de comando de incidente
  com comandante, operacoes e comunicacao nomeados e documento vivo do
  estado acrescentada a `docs/INCIDENT-RESPONSE.md`, especifica do cenario deste projeto.
  Referencia: Google SRE Workbook.
- **ESP-11 Injecao no cabecalho Host: PASSA.** API propria com cache publico da regra e respostas absolutas possiveis; teste novo de injecao no cabecalho Host em `tests/test_host_esp11.py` prova que Host forjado nao e refletido nem muda a resposta.
  Referencia: OWASP WSTG-INPV-17.
- **ESP-12 Configuracao segura por padrao: PASSA.** Linha de base por
  ajuste conferida contra o codigo nesta data, na tabela abaixo.
  Referencia: NIST SSDF PW.9.
- **ESP-13 Direitos do titular sem custo: PASSA.** Secao de direitos do
  artigo 18 da LGPD com canal nomeado, sem custo e registro acrescentada
  a `PRIVACY.md`, especifica do dado deste projeto.
- **ESP-14 Tabela de decisao: PASSA.** Teste executavel novo em
  `tests/test_tabela_decisao_esp14.py` exercendo as colunas viaveis da regra central: destaque de CBS e IBS por regime e data de emissao (`consultar`).
  Cobertura medida pelas colunas da tabela declarada no proprio teste,
  sem coluna viavel de fora. Referencia: ISTQB, tecnica de tabela de
  decisao, secao 4.2.3.

### Linha de base de configuracao segura por padrao (ESP-12)

| Ajuste | Valor por padrao conferido | Motivo |
| --- | --- | --- |
| Cabecalhos da API (`src/cbs_aliquota_api/app.py`) | CSP `default-src 'none'; frame-ancestors 'none'`, `X-Content-Type-Options: nosniff` e `Referrer-Policy: no-referrer` | resposta JSON sem superficie de pagina |
| Padroes de rede (`src/cbs_aliquota_api/config.py`) | host padrao 127.0.0.1, porta 8000, limite de 120 requisicoes por minuto e corpo maximo de 262.144 bytes | local por padrao, exposicao e escolha explicita |
| Cache | consulta com `Cache-Control: no-store` e regra publica com ETag conferidos em `tests/test_api.py` | valor calculado nao fica em cache compartilhado |

## ESP-15 a ESP-21 em 2026-12-27

Passada das sete praticas na API que responde qual aliquota de CBS e
IBS entra na nota. A demo nao exibe imagem de conteudo, logo srcset nao
tem onde entrar (ESP-15 N/A). O titulo da demo formula a pergunta que a
API responde (ESP-16). Os dois blocos de excecao do fuzz ganharam
comentario de que so a recusa prevista do contrato e aceitavel, qualquer
outra excecao continua reprovando (ESP-17). O .env.example foi completado
com o caminho alternativo dos dados, o navegador de verificacao e a
marca de CI (ESP-18). O workflow proprio de revisao de dependencias
passou a reprovar severidade alta no pull request (ESP-19). O SLO
registrou quando a issue horaria chama uma pessoa: aliquota divergente
da tabela vigente (ESP-20). A resposta vem de tabela com fonte e
vigencia, sem modelo (ESP-21 N/A).
