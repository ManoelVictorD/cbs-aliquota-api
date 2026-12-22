# Drill de rollback exercitado (ESP-10)

Exercício real, não só procedimento escrito: o artefato que o GitHub
Pages pública (`demo/`, o mesmo diretório que `pages.yml` envia) sobe num servidor local descartável, uma
versão defeituosa é publicada por cima, o health-check com o mesmo
critério do monitoramento horário (`uptime.yml`: título esperado na
página e `security.txt` respondendo 200) reprova a versão defeituosa,
o rollback republica o artefato anterior por troca atômica de
ponteiro e a saúde é verificada de novo. O RTO é medido em segundos,
da detecção da falha até a página saudável.

Script reproduzível: `python scripts/drill_rollback.py`. O mesmo script roda no CI em todo
push e pull request (job `drill-rollback` em
`.github/workflows/ci.yml`) e reprova o CI se a detecção ou o
rollback falharem.

Limite honesto: o drill mede o mecanismo de retorno do artefato. No
incidente real somam-se a detecção pela sonda horária (até 1 hora) e
a propagação do deploy no GitHub Pages (minutos), que são do
provedor e não deste repositório; o procedimento completo está em
`docs/ROLLBACK.md` e o alvo de RTO do mecanismo está em
`docs/SLO.md`.

## Execução registrada em 22/12/2026 (America/Sao_Paulo)

```text
deploy da versão anterior: saudavel (título esperado e security.txt 200)
falha injetada detectada: health-check reprovou a versão defeituosa
rollback concluido: página saudavel de novo
RTO_SEGUNDOS: 0.014
RESULTADO: PASSA
```

Resultado: PASSA, RTO medido de 0,014 segundos, dentro do alvo de
até 60 segundos para o mecanismo de rollback declarado no SLO.
