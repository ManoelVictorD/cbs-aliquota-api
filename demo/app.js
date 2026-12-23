"use strict";
/* Núcleo espelhado da API: mesma regra, mesmo resultado, contrato testado.
   A classe de redução e informada por quem chama; fora do recorte
   publicado a resposta e null com motivo, nunca número inventado. */

const FATORES = {
  padrao: 1, reducao_60: 0.4, reducao_30: 0.7,
  aliquota_zero: 0, cesta_basica: 0, administracao_publica: 1,
};
const AVISO_FISCAL = "Resposta de apoio a integração, com recorte declarado e fonte citada. " +
  "Não substitui orientação fiscal nem a conferência da norma vigente na emissão.";

function arredondar(valor) {
  return Math.round((valor + Number.EPSILON) * 10000) / 10000;
}

function consultar(entrada) {
  const data = entrada.dataEmissao;
  const ano = Number(data.slice(0, 4));
  const fator = FATORES[entrada.operacao];
  let fase, cbs = null, ibsEstadual = null, ibsMunicipal = null;
  let cobranca = null, vigencia, fundamento;
  const avisos = [];
  if (data < "2026-01-01") {
    fase = "anterior_ao_teste"; cobranca = false;
    vigencia = { inicio: null, fim: "2025-12-31" };
    fundamento = "CBS e IBS entram em teste em 2026 (LC nº 214/2025, arts. 343 e 346).";
    avisos.push("Data anterior ao ano de teste: alíquotas não se aplicam.");
  } else if (ano === 2026) {
    fase = "teste_2026"; cobranca = false;
    cbs = arredondar(0.9 * fator);
    ibsEstadual = arredondar(0.1 * fator);
    ibsMunicipal = 0;
    vigencia = { inicio: "2026-01-01", fim: "2026-12-31" };
    fundamento = "LC nº 214/2025, art. 343 (IBS estadual de teste) e art. 346 (CBS de teste).";
    avisos.push("Ano de teste: destaque com alíquotas de teste e dispensa do recolhimento " +
      "da CBS e do IBS no recorte declarado.");
    avisos.push("A classe de redução informada foi aplicada de forma proporcional as " +
      "alíquotas de teste; a classificação da operação é de quem chama.");
    if (entrada.operacao === "administracao_publica") {
      avisos.push("O redutor de 39,7% da administração pública foi fixado para 2027 " +
        "(Resolução do Senado nº 61/2026) e não foi aplicado ao teste de 2026.");
    }
  } else if (ano === 2027) {
    fase = "cobranca_2027"; cobranca = true;
    cbs = entrada.operacao === "administracao_publica"
      ? arredondar(10.4 * (1 - 0.397)) : arredondar(10.4 * fator);
    ibsEstadual = arredondar(0.05 * fator);
    ibsMunicipal = arredondar(0.05 * fator);
    vigencia = { inicio: "2027-01-01", fim: "2027-12-31" };
    fundamento = "EC nº 132/2023 (ADCT, arts. 126 e 127), LC nº 214/2025, arts. 344 e 347, " +
      "e Resolução do Senado nº 61, de 10/12/2026 (referência da CBS de 10,5% " +
      "para 2027, menos 0,1 ponto percentual: padrão de 10,4%).";
    avisos.push("PIS e Cofins extintos em 01/01/2027 para o regime regular; a CBS passa " +
      "a ser cobrada e o IBS segue em 0,1% (0,05% estadual e 0,05% municipal).");
    avisos.push("Redução de classe aplicada de forma proporcional, inclusive sobre o " +
      "desconto de 0,1 ponto percentual (LC nº 214/2025, art. 347, parágrafo 1).");
  } else if (ano === 2028) {
    fase = "transicao_2028"; cobranca = true;
    ibsEstadual = arredondar(0.05 * fator);
    ibsMunicipal = arredondar(0.05 * fator);
    vigencia = { inicio: "2028-01-01", fim: "2028-12-31" };
    fundamento = "LC nº 214/2025, arts. 344 e 347: IBS de 0,1% e desconto de 0,1 ponto " +
      "percentual na CBS também em 2028.";
    avisos.push("Alíquota de referência da CBS de 2028 ainda não fixada na conferência " +
      "de 22/12/2026: CBS devolvida como null, com a formula referência do ano " +
      "menos 0,1 ponto percentual. Não reutilize os 10,4% de 2027 em 2028.");
  } else {
    fase = "fora_do_recorte";
    vigencia = { inicio: "2029-01-01", fim: null };
    fundamento = "Transicao do IBS de 2029 a 2033 e referência anual da CBS (LC nº 214/2025).";
    avisos.push("A partir de 2029 o IBS sobe de forma gradual e a referência da CBS e anual: " +
      "esta versão dos dados não publica alíquota para esse período. Null com " +
      "motivo, nunca projecao inventada.");
  }
  if ((entrada.regime === "simples_nacional" || entrada.regime === "mei") && data >= "2026-01-01") {
    cbs = null; ibsEstadual = null; ibsMunicipal = null;
    avisos.push("Regime sem destaque pela regra geral no recorte: alíquotas de destaque " +
      "devolvidas como null. Quem opta pelo regime regular de CBS e IBS usa " +
      "regime simples_regime_regular.");
  }
  const ibsTotal = ibsEstadual != null && ibsMunicipal != null
    ? arredondar(ibsEstadual + ibsMunicipal) : null;
  const baseCentavos = entrada.valorBaseCentavos != null ? entrada.valorBaseCentavos : null;
  const valorCbs = baseCentavos != null && cbs != null
    ? Math.round(baseCentavos * cbs / 100) : null;
  const valorIbs = baseCentavos != null && ibsTotal != null
    ? Math.round(baseCentavos * ibsTotal / 100) : null;
  avisos.push(AVISO_FISCAL);
  return {
    regime: entrada.regime, documento: entrada.documento, operacao: entrada.operacao,
    data_emissao: data, fase,
    aliquota_cbs_percentual: cbs,
    aliquota_ibs_estadual_percentual: ibsEstadual,
    aliquota_ibs_municipal_percentual: ibsMunicipal,
    aliquota_ibs_total_percentual: ibsTotal,
    valor_base_centavos: baseCentavos,
    valor_cbs_centavos: valorCbs, valor_ibs_centavos: valorIbs,
    destaque: destaque(entrada), cobranca_cbs: cobranca, vigencia, fundamento,
    fontes: ["lc-214-2025", "resolução-senado-61-2026", "ato-conjunto-rfb-cgibs-4-2026"],
    avisos, versao_dados: "2026.12.22",
  };
}

function destaque(entrada) {
  const data = entrada.dataEmissao;
  if (data < "2026-01-01") {
    return { obrigatorio: false, desde: null, rejeicao_sefaz: null,
      observacao: "Antes de 2026 não havia destaque de CBS e IBS no recorte desta API." };
  }
  if (entrada.regime === "simples_nacional" || entrada.regime === "mei") {
    return { obrigatorio: false, desde: null, rejeicao_sefaz: null,
      observacao: "No recorte declarado, Simples Nacional sem opção pelo regime regular e MEI " +
        "recolhem no DAS e não destacam pela regra geral. Confirme o cronograma do " +
        "Ato Conjunto RFB/CGIBS nº 4/2026, alterado pelo nº 7/2026, para o seu documento." };
  }
  if (entrada.documento !== "nfe_55" && entrada.documento !== "nfce_65") {
    return { obrigatorio: null, desde: null, rejeicao_sefaz: null,
      observacao: "Cronograma deste documento não conferido nesta versão dos dados: o Ato " +
        "Conjunto RFB/CGIBS nº 4/2026 fixa datas por documento. Null significa " +
        "não publicado no recorte, nunca dispensa presumida." };
  }
  const obrigatorio = data >= "2026-08-03";
  return { obrigatorio, desde: "2026-08-03",
    rejeicao_sefaz: data.slice(0, 4) === "2026" ? false : null,
    observacao: obrigatorio
      ? "NF-e modelo 55 e NFC-e modelo 65 do regime regular: destaque obrigatório " +
        "desde 03/08/2026. Em 2026 a Sefaz ainda não rejeita a nota sem os campos " +
        "(Nota Técnica 2025.002, versão 1.61, de 09/12/2026, rejeição so em " +
        "homologação, produção sem data publicada), mas a obrigação ja vale. " +
        "Para 2027 em diante, a data de rejeição em produção não estava publicada " +
        "na conferência de 22/12/2026."
      : "Antes de 03/08/2026 o destaque na NF-e e na NFC-e do regime regular " +
        "ainda não era obrigatório pelo cronograma conferido." };
}

function paraCentavos(texto, campo) {
  const limpo = String(texto).trim().replace(/\./g, "").replace(",", ".");
  if (!/^\d+(\.\d{1,2})?$/.test(limpo)) {
    throw new Error(campo + ": informe um valor em reais, por exemplo 1000 ou 1000,50.");
  }
  const centavos = Math.round(Number(limpo) * 100);
  if (centavos <= 0 || centavos > 99999999999) {
    throw new Error(campo + ": valor fora do intervalo suportado, de R$ 0,01 a R$ 999.999.999,99; confira se não sobrou um zero a mais.");
  }
  return centavos;
}

function formatarReais(centavos) {
  if (centavos == null) return "";
  const inteiro = String(Math.floor(centavos / 100)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return "R$ " + inteiro + "," + String(centavos % 100).padStart(2, "0");
}

function formatarPercentual(valor) {
  if (valor == null) return "não publicado no recorte";
  return valor.toFixed(4).replace(/0+$/, "").replace(/\.$/, ",0").replace(".", ",") + "%";
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { consultar, paraCentavos, formatarReais, formatarPercentual };
}

/* Interface: só no navegador. Texto sempre por textContent. */
if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id);
  const FASES = {
    anterior_ao_teste: "Antes do teste: CBS e IBS ainda não existiam na nota.",
    teste_2026: "Ano de teste: destaque na nota, sem cobrança no recorte declarado.",
    cobranca_2027: "Cobrança valendo: CBS de verdade e IBS em 0,1%.",
    transicao_2028: "Transição de 2028: IBS conhecido, referência da CBS pendente.",
    fora_do_recorte: "Fora do recorte publicado: sem alíquota inventada.",
  };
  const CARIMBOS = {
    anterior_ao_teste: "sem destaque", teste_2026: "em teste",
    cobranca_2027: "cobrança valendo", transicao_2028: "referência pendente",
    fora_do_recorte: "fora do recorte",
  };

  function lerEntrada() {
    const data = $("data-emissao").value;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(data)) throw new Error("Data de emissão: informe a data no formato dia, mês e ano, por exemplo 15/01/2027.");
    const bruto = $("valor-base").value.trim();
    return {
      regime: $("regime").value, documento: $("documento").value,
      operacao: $("operacao").value, dataEmissao: data,
      valorBaseCentavos: bruto === "" ? null : paraCentavos(bruto, "Valor base"),
    };
  }

  function atualizar() {
    const erro = $("erro");
    const carregando = $("carregando");
    if (carregando) carregando.hidden = true;
    document.querySelector(".resultado").setAttribute("aria-busy", "false");
    try {
      const resultado = consultar(lerEntrada());
      erro.hidden = true;
      $("fase").textContent = FASES[resultado.fase];
      $("carimbo").textContent = CARIMBOS[resultado.fase];
      $("cbs").textContent = formatarPercentual(resultado.aliquota_cbs_percentual);
      $("ibs-estadual").textContent =
        formatarPercentual(resultado.aliquota_ibs_estadual_percentual);
      $("ibs-municipal").textContent =
        formatarPercentual(resultado.aliquota_ibs_municipal_percentual);
      $("ibs-total").textContent = formatarPercentual(resultado.aliquota_ibs_total_percentual);
      $("valor-cbs").textContent = resultado.valor_cbs_centavos != null
        ? " = " + formatarReais(resultado.valor_cbs_centavos) : "";
      $("valor-ibs").textContent = resultado.valor_ibs_centavos != null
        ? " = " + formatarReais(resultado.valor_ibs_centavos) : "";
      $("destaque").textContent = resultado.destaque.obrigatorio == null
        ? "cronograma não conferido"
        : resultado.destaque.obrigatorio ? "sim, obrigatório" : "não, no recorte";
      $("vigencia").textContent =
        (resultado.vigencia.inicio || "início aberto") + " a " +
        (resultado.vigencia.fim || "fim aberto");
      $("destaque-obs").textContent = resultado.destaque.observacao;
      $("fundamento").textContent = "Fundamento: " + resultado.fundamento;
      const lista = $("avisos");
      lista.replaceChildren(...resultado.avisos.map((texto) => {
        const item = document.createElement("li");
        item.textContent = texto;
        return item;
      }));
      $("json-resposta").textContent = JSON.stringify(resultado, null, 2);
    } catch (falha) {
      erro.textContent = falha.message;
      erro.hidden = false;
    }
  }

  const EXEMPLOS = {
    janeiro: { regime: "lucro_presumido", documento: "nfe_55", operacao: "padrao",
               data: "2027-01-15", valor: "1000" },
    teste: { regime: "lucro_real", documento: "nfe_55", operacao: "padrao",
             data: "2026-11-20", valor: "1000" },
    reduzida: { regime: "lucro_presumido", documento: "nfce_65", operacao: "reducao_60",
                data: "2027-02-10", valor: "250" },
    simples: { regime: "simples_nacional", documento: "nfce_65", operacao: "padrao",
               data: "2027-01-15", valor: "1000" },
  };
  function aplicarExemplo(nome) {
    const exemplo = EXEMPLOS[nome];
    $("regime").value = exemplo.regime;
    $("documento").value = exemplo.documento;
    $("operacao").value = exemplo.operacao;
    $("data-emissao").value = exemplo.data;
    $("valor-base").value = exemplo.valor;
    atualizar();
  }

  document.querySelectorAll("[data-exemplo]").forEach((botao) => {
    botao.addEventListener("click", () => aplicarExemplo(botao.dataset.exemplo));
  });
  $("formulario").addEventListener("input", atualizar);
  $("formulario").addEventListener("submit", (evento) => evento.preventDefault());
  aplicarExemplo("janeiro");
}
