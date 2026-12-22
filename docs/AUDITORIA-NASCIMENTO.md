# Auditoria de nascimento, 22/12/2026

Verificação local antes da publicação, com números medidos:

- 52 testes passando (unidade, integração HTTP, webhook e cache,
  contrato demo igual API igual CLI, snapshot, adversariais, dados,
  configuração e contrato de dados).
- Cobertura com branch de 96 por cento, travada em fail_under 95.
- Mutação dirigida 5 de 5 mortos, break 100.
- Fuzz do parser e da URL de webhook: 6000 entradas, nenhuma
  exceção fora do contrato.
- Lint e formatação ruff limpos; tipos com mypy limpos; design-lint
  com baseline da identidade nova registrada.
- Performance: demo inteira com 9.448 bytes gzip, abaixo do teto de
  60.000; núcleo p95 de 0,018 ms no orçamento executável.
- Frescor dos dados válido até 21/01/2027, com script que falha ao
  vencer.
- Detector de semelhança contra o repo modelo do mesmo tipo:
  0,02, abaixo de 0,70; varredura de sinais de padrão de IA sem
  reprovação no índice e no README.
- Canário de integridade novo plantado no README e no
  THREAT-MODEL, idêntico nos dois, URL nunca acessada.
- Grep de resíduo do modelo e de travessão nos materiais: limpo.
- Drill de rollback exercitado com RTO medido de 0,014 segundos.

QA visual: o Chromium local desta máquina recusa iniciar por
política do ambiente, então capturas, axe, console e overflow nas
8 larguras são provados pelo job visual e pelo console-check no CI,
com o artefato de capturas olhado e as baselines adotadas do CI
somente depois de conferidas. Nenhuma captura do modelo foi
reaproveitada.

Ressalvas honestas: a classe de redução é informada por quem chama,
porque classificar produto é decisão fiscal de quem emite; o
cronograma de destaque foi conferido para NF-e modelo 55 e NFC-e
modelo 65 do regime regular e outro documento devolve null com
motivo; a referência da CBS de 2028 não estava fixada na
conferência de 22/12/2026 e a resposta é null com a fórmula, nunca
reuso dos 10,4 por cento de 2027; webhook local em memória, sem
persistência, combinado com polling de mudanças.
