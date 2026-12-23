# Produto

Quem paga: desenvolvedor de ERP, e-commerce, emissor de nota e plataforma fiscal que precisa acertar alíquota e destaque na virada de 2026 para 2027, e contador que quer conferir a regra com a fonte ao lado.

Dor: a regra muda por regime, documento, operação e data. Em 2026 a nota destaca CBS de 0,9% em teste; em 01/01/2027 a CBS padrão passa a 10,4% e o IBS segue em 0,1%. Cerca de 72 mil empresas apresentaram destaque ausente ou parcial nos 30 dias anteriores a 15/11/2026, no recorte de quem emitiu mais de 150 documentos, segundo a Receita Federal, o CGIBS e o CFC em 19/11/2026.

Trabalho a fazer: antes de emitir, responder qual alíquota entra, se o destaque é obrigatório, qual a vigência da resposta e qual a fonte, e avisar quando a regra mudar.

North Star: consulta respondida com fonte, vigência e recorte declarado, sem número inventado fora do publicado.

Guarda: nenhuma resposta sem fundamento citado; fora do recorte, null com motivo; frescor vencido falha alto; nunca prometer classificação de produto nem substituir orientação fiscal.

Diferenciação: conferir nota já emitida é outro problema. Esta API responde a regra antes da emissão, local, livre, com OpenAPI, cache, auditoria e webhook de mudança, para o sistema de quem emite não depender de tabela copiada.

Fora do escopo: emitir nota, validar XML, classificar NCM, calcular crédito, split payment, imposto seletivo e regimes setoriais fora das classes declaradas.

## Passada ESP-01 a ESP-07 de 2026-12-23, produto (ESP-01)

Jobs-to-be-done (JTBD): o trabalho a fazer acima, antes de emitir, com fonte e vigencia na resposta.

Arvore de oportunidade e solucao (OST, Teresa Torres): resultado ligado a North Star, consulta respondida com fonte, vigencia e recorte antes da emissao. Oportunidades derivadas da dor: a tabela copiada envelhece sem avisar; a regra muda por regime, documento, operacao e data; fora do recorte o sistema chuta. Solucoes comparadas: API local com regra versionada, fonte e webhook de mudanca (adotada); planilha de aliquotas mantida a mao (descartada, envelhece em silencio); servico hospedado pago de terceiro (descartada, custo e dependencia para regra publica). Teste de suposicao: consultar os recortes de 2026 e 2027 e conferir destaque, vigencia e fonte; hipotese de aceite: toda resposta do recorte traz fundamento e fora dele volta nulo com motivo, a medir na suite.

Classificacao de Kano (Kano e outros, 1984), hipotese sem amostra coletada e sem coeficiente inventado, a validar com quem usa. Obrigatoria incompleta reprova o lancamento; indiferente e reversa nao entram sem justificativa registrada.

| Funcionalidade | Classe de Kano |
|---|---|
| Aliquota e destaque com fonte e vigencia | Obrigatória |
| Fora do recorte, nulo com motivo, sem chute | Obrigatória |
| Frescor vencido falha alto | Obrigatória |
| Webhook de mudanca de regra assinado | Desempenho |
| Cache com ETag forte | Desempenho |
| Demo que mostra a ficha conferida com carimbo | Atrativa |
| Metodologia e fontes consultaveis pela API | Atrativa |
| Painel de vaidade com contador de consultas | Indiferente |
| Classificar NCM ou prometer orientacao fiscal | Reversa |

Priorizacao por custo de atraso dividido pela duracao (CD3, Reinertsen): fila ordenada pela razao entre custo de atrasar e duracao ate resultado utilizavel. Sem medicao de custo por semana neste repositorio, nenhum numero e inventado; a ordem abaixo declara o motivo do custo e a classe de duracao, e vira numero quando houver base medida.

| Ordem | Item | Custo de atrasar | Duracao |
|---|---|---|---|
| 1 | Virada de vigencia 2026 para 2027 conferida | errar a data erra a nota de todo cliente no dia da virada | curta |
| 2 | Novos regimes e classes declaradas | cada classe destrava um segmento, sem prazo unico | media |
| 3 | Novos consumidores de webhook | amplia alcance sem mudar a regra | media |
