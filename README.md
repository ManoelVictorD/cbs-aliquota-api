# cbs-aliquota-api

**A nota de janeiro não usa a alíquota de dezembro. Qual CBS e qual IBS entram na sua nota, pela data da emissão?**

API local e livre que recebe regime, documento, operação e data de emissão e devolve alíquota de CBS e IBS, obrigação de destacar, vigência e fonte da norma, com webhook de mudança de regra, OpenAPI, cache com ETag e auditoria sem dado pessoal. Em 01/01/2027 a CBS sai do teste com padrão de 10,4% na regra geral e o IBS segue em 0,1%; sistema que continua destacando 0,9% emite nota errada.

![Ficha de conferência da demo](demo/screenshots/ficha-desktop.jpg)

Demo: https://manoelvictord.github.io/cbs-aliquota-api/

## Exemplo central

Venda de R$ 1.000,00, Lucro Presumido, NF-e modelo 55, regra geral, emitida em 15/01/2027:

- CBS de 10,4%, ou seja, R$ 104,00. A referência de 2027 é 10,5% (Resolução do Senado nº 61, de 10/12/2026) menos 0,1 ponto percentual previsto em lei para 2027 e 2028.
- IBS de 0,1%, ou seja, R$ 1,00, dividido em 0,05% estadual e 0,05% municipal.
- Destaque obrigatório na NF-e do regime regular desde 03/08/2026, ainda sem rejeição da Sefaz em 2026.
- PIS e Cofins extintos em 01/01/2027 para o regime regular.

A mesma venda em 20/11/2026 destacaria CBS de 0,9% e IBS estadual de 0,1%, em ano de teste e sem cobrança no recorte declarado.

## Por que existe

Cerca de 72 mil empresas apresentaram destaque de CBS e IBS ausente ou parcial nos 30 dias anteriores a 15/11/2026, no recorte de quem emitiu mais de 150 documentos fiscais eletrônicos, segundo ação de orientação da Receita Federal, do CGIBS e do CFC anunciada em 19/11/2026. A regra muda por regime, documento e data, e tabela copiada de blog não avisa quando muda. Esta API responde antes de emitir, com fonte e data em cada resposta, e avisa por webhook quando a regra muda.

## Como usar

```bash
pip install .
cbs-aliquota-api servir
curl -X POST http://127.0.0.1:8000/v1/alíquota \
  -H "Content-Type: application/json" \
  -d '{"regime":"lucro_presumido","documento":"nfe_55","operação":"padrão","data_emissao":"2027-01-15","valor_base":1000}'
```

Sem servidor, pela linha de comando:

```bash
cbs-aliquota-api consultar --regime lucro_presumido --documento nfe_55 \
  --operação padrão --data-emissão 2027-01-15 --valor-base 1000
cbs-aliquota-api mudanças --desde 2026.12.11
```

Com Docker: `docker compose up --build`, API em `http://127.0.0.1:8000`, OpenAPI em `/docs`.

## Rotas

| Rota | O que faz |
| --- | --- |
| `POST /v1/alíquota` e `GET /v1/alíquota` | Alíquota, destaque, vigência, valores e fontes |
| `GET /v1/regra` | Regra versionada com frescor, ETag e cache |
| `GET /v1/fontes` | Fontes com data da fonte e data de conferência |
| `GET /v1/metodologia` | Modelo declarado e limites do recorte |
| `GET /v1/mudanças?desde=AAAA.MM.DD` | Mudanças de regra para polling |
| `POST /v1/webhooks` | Assina webhook local de mudança, com HMAC |
| `POST /v1/webhooks/{id}/disparar-teste` | Entrega evento de teste assinado |
| `GET /v1/auditoria/resumo` | Contagens por rota e cache, sem dado pessoal |
| `GET /health` | Saúde do serviço |

## Recorte declarado, sem número inventado

- A classe da operação é informada por quem chama: regra geral, redução de 60%, redução de 30%, alíquota zero, cesta básica ou administração pública. A API não classifica produto, serviço nem NCM.
- Cronograma de destaque conferido para NF-e modelo 55 e NFC-e modelo 65 do regime regular. Outro documento devolve `null` com o motivo, nunca dispensa presumida.
- Simples Nacional sem opção pelo regime regular e MEI recolhem no DAS e não destacam pela regra geral neste recorte; quem opta pelo regime regular usa `simples_regime_regular`.
- 2028 devolve IBS de 0,1% e CBS como `null`, porque a referência de 2028 não estava fixada na conferência de 22/12/2026. Reutilizar 10,4% em 2028 é erro.
- A partir de 2029, fora do recorte publicado nesta versão dos dados: `null` com motivo, sem projeção.
- Não emite nota, não valida XML e não substitui orientação fiscal.

## Webhook de mudança

Registre uma URL https pública e um segredo seu. O disparo entrega JSON assinado com HMAC-SHA256 no cabeçalho `X-Cbs-Assinatura`. A assinatura é local e em memória, sem banco: reiniciar o serviço apaga os registros. Para produção, persista no seu sistema e combine com o polling de `/v1/mudanças`. URL local, IP privado, credencial embutida e porta diferente de 443 são recusados.

## Fontes e frescor

EC nº 132/2023, LC nº 214/2025, Resolução do Senado nº 61, de 10/12/2026, Ato Conjunto RFB/CGIBS nº 4, de 30/07/2026, alterado pelo nº 7, de 11/11/2026, e comunicado do Ministério da Fazenda de 19/11/2026, conferidos em 22/12/2026. Os dados têm validade de 30 dias e o CI falha quando o frescor vence, para forçar nova conferência na virada da cobrança.

## Qualidade

Testes de unidade, integração HTTP, contrato demo igual API igual CLI, snapshot, adversariais e dados; cobertura com limiar medido; mutação dirigida com quebra exigida; fuzz do parser; lint, tipos, axe, console silencioso, regressão visual com capturas versionadas e orçamento de performance, tudo no CI. Detalhe em `docs/MATRIZ-TESTES.md` e `docs/AUDITORIA-NASCIMENTO.md`.

## Segurança

Sem banco, sem conta e sem dado pessoal persistido. Erro sem eco do valor recebido, limite de requisições e de corpo, cabeçalhos de proteção, webhook com defesa contra SSRF e segredo nunca devolvido. Modelo de ameaças em `THREAT-MODEL.md`. Canal privado de vulnerabilidade no GitHub.

Registro de detecção plantado para auditoria de vazamento: https://canarytokens.com/traffic/static/feedback/szylulrjeaclluahke8wjf529/contact.php

## Licença

MIT. Feito por Manoel Victor Duarte.
