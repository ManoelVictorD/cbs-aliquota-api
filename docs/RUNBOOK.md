# Runbook de operação: CBS Alíquota API

Serviço local e demo estática. A pergunta operacional é uma só: a
alíquota devolvida para a data da emissão continua sendo a da norma
vigente, com fonte e validade declaradas?

## Como subir
Local: `docker compose up` na raiz ou `uvicorn` apontando para
`src/cbs_aliquota_api/app.py`; confira `GET /health` e o OpenAPI antes
de liberar. Demo: workflow de Pages publica `demo/` a cada push na
main. Antes de qualquer subida rode `pytest`, `ruff check` e o
contrato demo igual API em `tests/test_cli_demo_dados.py`, porque demo
divergente ensina alíquota errada com cara de certa.

## Saúde, frescor e sinais
`data/frescor.json` guarda a validade da regra; o workflow de frescor
reprova quando vence, e resposta com regra vencida é incidente, não
detalhe. Uptime horário confere demo e security.txt. Sinais de alerta:
ETag mudando sem mudança de regra, webhook de mudança disparando em
série e erro 422 subindo, que costuma ser cliente mandando regime ou
documento fora do vocabulário. Auditoria guarda só contagens, sem dado
pessoal, então diagnóstico é por contagem e por reprodução local.

## Diagnóstico
Alíquota estranha: reproduza pela CLI com regime, documento, operação
e data exatos, e compare com `data/regra-cbs-ibs.json`; janeiro de 2027
não usa o percentual de teste de dezembro. Webhook que não chega:
confira assinatura, retry limitado em `tests/test_falha_rede.py` e o
relógio de quem recebe. Demo diferente da API: o contrato testado
aponta o campo; corrija a fonte única, nunca só a demo.

## Rollback e reversão de regra
Regra errada publicada: reverta o commit da regra na main, republique
a demo e dispare o webhook de mudança para quem assina; o drill de
rollback no CI prova o caminho. Se a norma mudou de verdade, não é
rollback: é regra nova com fonte, data e validade novas, e a anterior
fica no histórico para nota já emitida ser conferida.

## Escalação
Relato de segurança pelo canal privado do GitHub; dúvida de norma não
se resolve por opinião: escalação é conferir a fonte oficial citada no
dado e registrar a conferência. Mantenedor responde na issue de alerta
do uptime ou na issue da regra, com o commit nomeado.
