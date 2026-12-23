# Histórico de mudanças

## Nao lancado (2026-12-23)
- passada ESP-15 a ESP-21 de 2026-12-23 (16:30, frente lote): matriz re-verificada em docs/ESPECIALISTAS.md, sugestão de correção WCAG 3.3.3 aplicada onde havia formulário real.
- passada ESP-08 a ESP-14 de 2026-12-23: matriz zerada em docs/ESPECIALISTAS.md, postmortem sem culpa, plano de comunicacao de incidente com dado pessoal e confirmacao com regressao apos correcao registrados, com correcao executavel onde a superficie existe.

- passada ESP-01 a ESP-07: OST, Kano hipotese, CD3, contextos, jornada, percurso cognitivo, camadas CSS na demo, dados e mobile decididos.

## 1.0.1, 22/12/2026

- Correção da auditoria recorrente: entrega do webhook com retry
  limitado a 3 tentativas só para falha transitória, espera crescente
  e degradação visível no resultado, provada por injeção de falha de
  rede com proxy TCP local e toxics de latência, corte e timeout;
  SSRF codificado em decimal, hex e octal, CRLF e host com sublinhado
  ou percentual recusados já no registro; campo extra proibido e
  booleano recusado como valor na API; disparo do webhook fora do
  event loop; suíte adversária da API com 97 testes no total.

## 1.0.0, 22/12/2026

- Nascimento do projeto: núcleo de alíquota de CBS e IBS por regime,
  documento, operação e data, com destaque, vigência e fonte; API
  FastAPI com OpenAPI, cache com ETag, auditoria por contagens e
  webhook de mudança assinado com defesa contra SSRF; CLI e demo no
  GitHub Pages sobre o mesmo núcleo com contrato testado; dados com
  fonte e frescor de 30 dias; testes, mutação, fuzz, QA visual e CI
  de segurança completos.
