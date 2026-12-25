# Resposta a incidente

1. Confirmar o sintoma com caso concreto reproduzível.
2. Se for erro de cálculo publicado, corrigir, testar e publicar na
   mesma passada; registrar no CHANGELOG o caso e a correção.
3. Se for vulnerabilidade, seguir SECURITY.md pelo canal privado.
4. Se for dado vencido, seguir o runbook de frescor.

## Comunicacao de incidente com dado pessoal (ESP-13, 2026-12-23)

Criterio do catalogo inserido em 2026-12-22. Fonte: LGPD, Lei
13.709/2018, artigo 48, e Resolucao CD/ANPD 15/2024.

1. Ao conhecer incidente de seguranca, avaliar na mesma passada se ha
   dado pessoal envolvido e risco ou dano relevante aos titulares.
   Neste produto: nenhum dado pessoal persistido; a consulta traz regime, documento, operacao, data e valor na requisicao.
2. Se o criterio legal se aplicar, comunicar a ANPD e os titulares em
   ate tres dias uteis do conhecimento, com a natureza dos dados, os
   titulares afetados, as medidas adotadas e o canal de contato;
   complemento fundamentado entra depois, sem esperar o fechamento.
3. Registrar todo incidente, comunicado ou nao, com data, avaliacao,
   decisao e prova, e guardar o registro por no minimo cinco anos.
4. Sem dado pessoal envolvido, o registro declara isso com a prova da
   avaliacao, em vez de silenciar o incidente.

## Comando de incidente (ESP-10, 2026-12-25)

Esta API responde qual CBS e qual IBS entram na nota pela data de
emissão, com vigência e fonte da norma, cache com ETag e webhook de
mudança de regra. O incidente típico é alíquota errada publicada: nota
emitida com destaque errado em janeiro porque o sistema seguiu com a
regra de dezembro. Também contam API fora do ar, cache servindo regra
velha depois da troca e segredo de webhook vazado. Papéis nomeados na
linha do Google SRE Workbook.

O limiar de declaração é um caso dourado que não fecha. Venda de
R$ 1.000,00, Lucro Presumido, NF-e modelo 55, regra geral, emitida em
15/01/2027, precisa devolver CBS de 10,4% e IBS de 0,1%, com destaque
obrigatório e fonte citada. Se devolver 0,9% de CBS, se a mesma venda em
20/11/2026 deixar de refletir o ano de teste, se o ETag não mudar quando
a regra muda ou se assinatura de webhook falhar em sequência, o
incidente está declarado. Relato de vulnerabilidade entra pelo canal
privado do GitHub; erro de alíquota com caso concreto e sem dado pessoal
pode vir pela issue pública de modelo próprio.

Comandante do incidente: Manoel Victor Duarte, que decide reverter a
regra, suspender o webhook, trocar segredo ou declarar o fim.
Operações: o mantenedor com apoio da Pôti, congelando a publicação de
regra nova, revertendo o contêiner e os dados da regra para o estado
íntegro anterior, limpando o cache para nenhum cliente seguir com ETag
velho e rodando a suíte com o caso dourado antes de reabrir.
Comunicação: o mantenedor, com resposta inicial em até sete dias no
canal privado e aviso aos integradores dizendo a janela em que a
resposta esteve errada, para que notas emitidas nela sejam conferidas
com o contador, sem prometer correção fiscal por eles.

Reversão só se declara com três leituras concordando: caso dourado de
janeiro e caso de novembro corretos, ETag novo após a troca de regra e
webhook de mudança entregue e assinado para quem assina. Auditoria do
período continua sem dado pessoal, como o produto promete.

Documento vivo do estado: nota única com regime, documento, operação e
data do caso que falhou, resposta errada e certa, horários, HEAD e
versão da regra, decisão do comandante, destino do cache e do webhook e
as três leituras de prova, atualizada até o encerramento.
