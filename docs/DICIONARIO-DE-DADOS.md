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

## Passada ESP-01 a ESP-07 de 2026-12-23, dados (ESP-06)

Grao declarado: uma linha por regra de regime, documento e operacao com vigencia de inicio e fim. Camada semantica: aliquota, destaque obrigatorio e recorte tem definicao unica neste dicionario; API, CLI e demo leem a mesma definicao, sem recalculo local divergente, com contrato testado entre as tres. Variacao lenta tipo 2 aplicada ao desenho dos dados versionados: regra nova nao apaga a anterior, cada versao carrega vigencia de inicio e fim e a consulta por data liga o fato a versao da data do fato; chave substituta e indicador de linha atual sao N/A sem armazem dimensional, a vigencia datada cumpre o papel aqui.

Contrato de dados: campo novo ou renomeado atualiza este dicionario e o teste de contrato na mesma passada; divergencia entre dado e definicao reprova no CI onde ha suite de contrato.
