# Privacidade

A cbs-aliquota-api não coleta, não persiste e não transmite dado
pessoal. A consulta roda sobre regime, documento, operação, data e
valor informados na requisição, e a resposta volta para quem chamou.
A auditoria registra só rota, método, status, duração e identificador
da requisição, sem corpo e sem valor monetário. O segredo de webhook
fica em memória e nunca é devolvido. A demo calcula no navegador e
não envia nada para servidor.
