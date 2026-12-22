# ADR 0001: decisões de nascimento

- Dinheiro em centavos inteiros e alíquota em Decimal no núcleo; float
  nunca decide valor de tributo.
- Classe de redução informada por quem chama, nunca classificação
  presumida de produto ou serviço: a API responde a regra, não o
  enquadramento fiscal de cada item.
- Fora do recorte publicado, null com motivo: referência da CBS de
  2028 e cronograma de documento não conferido não viram número nem
  dispensa presumida.
- Webhook local em memória com defesa contra SSRF e HMAC, combinado
  com polling de mudanças; persistência é de quem integra.
- Cache de 300 segundos com ETag forte nas respostas da regra, porque
  norma muda por publicação, não por segundo.
- Sem banco, sem autenticação e sem estado persistido: a consulta é
  pública e a entrada não precisa persistir.
- Demo em HTML, CSS e JS puros com núcleo espelhado e contrato
  testado, pelo orçamento de celular registrado em docs/DESIGN.md.
