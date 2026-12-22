# Dicionário de dados

| Campo | Tipo | Significado |
| --- | --- | --- |
| `regime` | texto | `lucro_real`, `lucro_presumido`, `simples_nacional`, `simples_regime_regular` ou `mei` |
| `documento` | texto | `nfe_55`, `nfce_65`, `nfse`, `cte_57`, `mdfe_58` ou `outro_dfe` |
| `operação` | texto | Classe informada: `padrão`, `reducao_60`, `reducao_30`, `aliquota_zero`, `cesta_basica` ou `administracao_publica` |
| `data_emissao` | data ISO | Data da emissão que decide a fase da regra |
| `valor_base` | número opcional | Valor base em reais, até duas casas decimais |
| `aliquota_cbs_percentual` | número ou null | CBS em percentual; null fora do recorte publicado |
| `aliquota_ibs_total_percentual` | número ou null | Soma das parcelas estadual e municipal do IBS |
| `valor_cbs_centavos` | inteiro ou null | Valor da CBS em centavos, arredondamento metade para cima |
| `destaque.obrigatório` | booleano ou null | Obrigação de destacar; null quando o cronograma do documento não foi conferido |
| `destaque.rejeicao_sefaz` | booleano ou null | Rejeição da nota sem os campos; null quando não publicado |
| `vigência` | objeto | Início e fim da vigência da resposta |
| `fundamento` | texto | Norma que sustenta a resposta |
| `versao_dados` | texto | Versão dos dados no formato AAAA.MM.DD |
| `frescor.valido_ate` | data ISO | Data até a qual a conferência dos dados vale |
