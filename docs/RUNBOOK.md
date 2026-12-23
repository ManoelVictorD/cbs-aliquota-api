# Operação da cbs-aliquota-api

API local que responde, para regime, documento, operação e data de
emissão, qual CBS e qual IBS entram na nota, com vigência e fonte da
norma. O erro que importa aqui é destacar alíquota de outro mês: em
janeiro de 2027 a regra geral muda e quem segue no percentual do teste
emite NF-e errada.

## Subida do serviço

Suba com `cbs-aliquota-api servir` ou, em contêiner,
`docker compose up --build`. A configuração de ambiente está descrita
em `.env.example` e a regra vigente mora em `data/regra-cbs-ibs.json`.
Antes de publicar regra nova, rode a verificação completa do repo e
confirme a resposta do exemplo central do README, a venda de janeiro
de 2027 em Lucro Presumido.

## Saúde e frescor da norma

O sinal básico é `GET /health` respondendo; o sinal que realmente
protege é o frescor de `data/frescor.json` dentro da validade. Frescor
vencido no CI manda reconferir a norma da CBS e do IBS nas fontes
citadas em `data/regra-cbs-ibs.json`, atualizar dado e data de
conferência e só então publicar. Esticar validade sem reler a fonte é
proibido neste repo, porque alíquota velha com data nova é o defeito.

## Diagnóstico: alíquota errada e webhook mudo

Alíquota contestada se reproduz com o caso completo da issue, regime,
documento, operação e data, virando teste que falha antes da correção;
a correção entra citando a fonte da norma. Webhook que não entrega:
confira se a URL do receptor é https pública na porta 443, se ele
valida o HMAC sobre o corpo bruto e se o serviço reiniciou, pois as
assinaturas vivem em memória e somem no restart.

## Rollback da regra

Não há banco nem migração: voltar é publicar a tag anterior, e a regra
volta junto porque está versionada em `data/regra-cbs-ibs.json`. O
drill de `scripts/drill_rollback.py` exercita esse retorno a cada
push, publicando o artefato, injetando versão defeituosa, detectando
pelo `GET /health` e medindo o RTO. Depois do retorno, confira a saúde,
rode a verificação completa e anote causa e correção no CHANGELOG
antes de republicar a alíquota com a fonte reconferida.

## Postmortem e escalação

Incidente relevante fechado vira registro escrito neste repositório,
com impacto, linha do tempo, causas contribuintes e ações preventivas
com dono e prazo, revisado antes de fechar e ligado ao commit da
correção. A referência é o capítulo 15 do Google SRE Book, Postmortem
Culture, critério inserido no catálogo em 2026-12-22: sem apontar
pessoa como causa, porque quem falhou foi o sistema. Erro de alíquota
vai para issue com o caso inteiro; falha de segurança segue o canal
privado do SECURITY.md. O mantenedor é o dono do repositório.
