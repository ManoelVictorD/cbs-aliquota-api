# Modelo de ameaças: cbs-aliquota-api

Superfície: API HTTP local sem autenticação (consulta pública da regra), CLI, demo estática no GitHub Pages, webhook de saída e dados versionados da CBS e do IBS. Não há banco, conta de usuário nem dado pessoal persistido. O único segredo é o segredo de webhook informado por quem registra, guardado só em memória e nunca devolvido.

## Ativos e fronteiras

- Correção da alíquota e do destaque: erro aqui vira nota errada de quem integra.
- Segredo de webhook: vazamento permite forjar evento de mudança de regra.
- Disponibilidade local: abuso de requisição não pode derrubar o serviço de quem hospeda.
- Rede de quem hospeda: webhook não pode virar vetor de SSRF para a rede interna.

## Ameaças e proteções

| Ameaça | Proteção | Evidência |
| --- | --- | --- |
| Entrada maliciosa ou absurda | Validação estrita de regime, documento, operação, data e valor, campo desconhecido recusado, erro sem eco | testes adversariais e fuzz de 6000 entradas |
| Alíquota velha ou inventada | Fonte e data em cada resposta, frescor de 30 dias que falha no CI ao vencer, null com motivo fora do recorte | `data/frescor.json`, `scripts/frescor_check.py` |
| SSRF pelo webhook | Somente https público na porta 443, sem credencial embutida, host local e IP não público recusados, resolução conferida antes da entrega, sem redirect, tempo limite de 10 segundos | `core/webhook.py` e testes de URL recusada |
| Evento forjado | HMAC-SHA256 do corpo com o segredo de quem assina, cabeçalho `X-Cbs-Assinatura` | teste de entrega assinada |
| Segredo vazado em resposta ou log | Segredo nunca devolvido, auditoria só com rota, método, status e duração | teste de registro sem segredo |
| Abuso de volume | Limite de requisições por minuto e de tamanho de corpo, respostas 429 e 413 | testes de limite |
| XSS na demo | Texto sempre por `textContent`, sem `innerHTML` com dado externo, sem leitura da query | QA visual e console silencioso |
| Dependência comprometida | Versões fixadas, Dependabot, pip-audit, CodeQL, Semgrep, gitleaks, TruffleHog e SBOM no CI | workflows do repositório |
| Vazamento do código ou dos dados | Canário de detecção plantado e conferido por trava no CI, sem acessar a URL | workflow `canary-trava` |

## Riscos residuais declarados

- DNS rebinding entre a conferência de resolução e a conexão do webhook não é eliminado por completo em biblioteca padrão; quem hospeda em rede sensível deve isolar a saída.
- A regra tributária muda por norma nova: frescor vencido reprova o CI, mas quem usa versão antiga sem atualizar assume a defasagem. O polling de `/v1/mudanças` e o webhook existem para isso.
- Sem autenticação por desenho, porque a consulta é pública e local; quem expuser a API na internet deve colocar o seu próprio controle de acesso e limite na frente.

## Catálogo de classes conferidas

Classes de falha do catálogo interno A57 a A64 e matriz A65 conferidas no nascimento: entrada, autenticação e sessão sem superfície, autorização sem superfície, segredo, dependência, CI, dado com fonte e frescor, interface e acessibilidade, cada uma com teste ou N/A por superfície inexistente registrado em `docs/AUDITORIA-NASCIMENTO.md` e `docs/ESPECIALISTAS.md`.

Registro de detecção plantado para auditoria de vazamento: https://canarytokens.com/traffic/static/feedback/szylulrjeaclluahke8wjf529/contact.php
