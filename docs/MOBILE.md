# Celular

Demo responsiva de 320 a 1920 px, alvo de toque de 44 px, nenhuma
ação essencial dependente de hover, número extremo quebra linha sem
estourar a ficha e rolagem até o fim sem tela vazia. Verificação em
`scripts/qa_visual.py` com capturas mobile, tablet e desktop e
matriz de larguras 320, 390, 430, 768, 1024, 1280, 1440 e 1920 px.

PWA instalável e share_target N/A justificados: o produto é a API
com núcleo de regra e a demo é a vitrine conferível dele. Instalar a
demo como app offline arriscaria responder com regra vencida sem o
frescor de 30 dias reprovar na cara de quem usa, e receber texto
compartilhado de terceiro como entrada forjaria regime e data com
cara de conferência. Quem integra usa a API ou a CLI, com o mesmo
núcleo e a mesma fonte.
