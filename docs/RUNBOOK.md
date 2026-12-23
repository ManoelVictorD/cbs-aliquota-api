# Runbook

Subir: `cbs-aliquota-api servir` ou `docker compose up --build`. Saúde:
`GET /health`. Configuração por ambiente em `.env.example`.

Frescor vencido no CI: reconferir a norma da CBS e do IBS nas fontes
de `data/regra-cbs-ibs.json`, atualizar os dados e `data/frescor.json`
com a nova data de conferência, rodar a verificação completa e
publicar. Nunca só esticar a validade sem reconferir a fonte.

Erro de alíquota relatado: reproduzir com o caso da issue em teste
antes de corrigir; correção entra com teste que falhava e fonte citada.

Webhook que não entrega: conferir se a URL é https pública na porta
443, se o receptor valida o HMAC do corpo bruto e se o serviço não
reiniciou, porque as assinaturas vivem em memória.

## Postmortem sem culpa (ESP-10, 2026-12-23)

Incidente relevante fechado ganha registro escrito neste repositorio:
impacto, linha do tempo, causas contribuintes e acoes preventivas com
dono e prazo, revisado antes de fechar. Sem apontar pessoa como causa:
o sistema e que falhou. Fonte do criterio: Google SRE Book, capitulo
15, Postmortem Culture, inserido no catalogo em 2026-12-22. Superficie
operada aqui: API FastAPI local e demonstracao estatica, sem coleta. A licao vira criterio, teste ou trava
quando couber, e o registro fica ligado ao commit da correcao.
