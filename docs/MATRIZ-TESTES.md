# Matriz de testes

| Camada | Cobertura | Comando |
| --- | --- | --- |
| Unidade | Fases de 2025 a 2030, reduções, administração pública, Simples, documento sem cronograma, arredondamento | `pytest tests/test_aliquota.py` |
| Integração HTTP | Rotas, ETag, cache, OpenAPI, erros sem eco, limites, webhook | `pytest tests/test_api.py` |
| Webhook e cache | URL recusada, HMAC, entrega e falhas, TTL | `pytest tests/test_webhook_cache.py` |
| Adversário de API | Injeção, XSS sem eco, SSRF codificado, CRLF, corpo gigante e malformado, método trocado, campo extra, limite de requisições | `pytest tests/test_adversario_api.py` |
| Falha de rede | Injeção de falha com proxy TCP local e toxics de latência, corte e timeout; retry com limite e degradação visível | `pytest tests/test_falha_rede.py` |
| Contrato | Demo igual API igual CLI nos casos centrais, snapshot de janeiro de 2027 | `pytest tests/test_cli_demo_dados.py` |
| Dados | Contrato de forma e domínio, frescor com validade, configuração | `python scripts/contrato_dados.py` |
| Mutação | Cinco mutantes da regra com quebra exigida | `python scripts/mutation_check.py` |
| Fuzz | Parser de entrada e URL de webhook com 6000 entradas | `python fuzz/fuzz_target.py` |
| Visual | Console zero, axe sem crítico nem sério, overflow nas larguras da matriz, estados e capturas | `python scripts/qa_visual.py` |
| Performance | Demo em gzip e núcleo p95 dentro do orçamento | `python scripts/perf_budget.py` |
| Carga | Cenário k6 da rota de consulta | `k6 run tests/carga.k6.js` |
| Segurança | CodeQL, Semgrep, gitleaks, TruffleHog, Socket, ZAP, SBOM e Scorecard | workflows do GitHub |
| Rollback | Drill exercitado com RTO medido | `python scripts/drill_rollback.py` |

Camadas sem superfície neste projeto, com motivo: banco e migração, porque não há persistência; autenticação e sessão, porque a consulta é pública e local; firmware e hardware, porque não há dispositivo; aplicativo móvel nativo, porque a demo responsiva é a interface de celular.

## Confirmacao e regressao apos correcao (ESP-14, 2026-12-23)

Criterio do catalogo inserido em 2026-12-22. Fonte: ISTQB Certified
Tester Foundation Level Syllabus v4.0, secao 2.2.3. Toda correcao de
defeito reexecuta o caso que falhou nas mesmas condicoes, provando a
correcao, e roda a regressao por analise de impacto do entorno
afetado, provando que a mudanca nao quebrou o resto. O caso que
provou a correcao fica guardado na suite, nunca so no relatorio.
Conferencia desta passada: nenhum GAP aberto real nesta matriz; cada
camada tem teste com comando ou N/A por superficie inexistente.
