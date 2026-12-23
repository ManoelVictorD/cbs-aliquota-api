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

## Passada ESP-01 a ESP-07 de 2026-12-23, mobile (ESP-07)

PWA instalavel e share_target seguem N/A justificados acima: o produto e a API e a demo e ficha de conferencia. Armazenamento persistente: N/A, a demo nao guarda dado critico no aparelho. Sincronizacao periodica em segundo plano: N/A por superficie inexistente, sem PWA instalavel e sem dado do usuario para sincronizar; mudanca de regra chega por webhook a quem assina.

Fila de escrita offline com Background Sync: N/A onde nao ha escrita para servidor a sincronizar; escrita local segue no aparelho e exportacao e manual. Save-Data e rede lenta: interface sem midia pesada obrigatoria e leitura principal sem depender de rede onde o desenho e local ou estatico.
