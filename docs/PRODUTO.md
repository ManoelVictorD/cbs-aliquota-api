# Produto

Quem paga: desenvolvedor de ERP, e-commerce, emissor de nota e plataforma fiscal que precisa acertar alíquota e destaque na virada de 2026 para 2027, e contador que quer conferir a regra com a fonte ao lado.

Dor: a regra muda por regime, documento, operação e data. Em 2026 a nota destaca CBS de 0,9% em teste; em 01/01/2027 a CBS padrão passa a 10,4% e o IBS segue em 0,1%. Cerca de 72 mil empresas apresentaram destaque ausente ou parcial nos 30 dias anteriores a 15/11/2026, no recorte de quem emitiu mais de 150 documentos, segundo a Receita Federal, o CGIBS e o CFC em 19/11/2026.

Trabalho a fazer: antes de emitir, responder qual alíquota entra, se o destaque é obrigatório, qual a vigência da resposta e qual a fonte, e avisar quando a regra mudar.

North Star: consulta respondida com fonte, vigência e recorte declarado, sem número inventado fora do publicado.

Guarda: nenhuma resposta sem fundamento citado; fora do recorte, null com motivo; frescor vencido falha alto; nunca prometer classificação de produto nem substituir orientação fiscal.

Diferenciação: conferir nota já emitida é outro problema. Esta API responde a regra antes da emissão, local, livre, com OpenAPI, cache, auditoria e webhook de mudança, para o sistema de quem emite não depender de tabela copiada.

Fora do escopo: emitir nota, validar XML, classificar NCM, calcular crédito, split payment, imposto seletivo e regimes setoriais fora das classes declaradas.
