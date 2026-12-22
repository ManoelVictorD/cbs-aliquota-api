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
