# Design da demo: ficha de conferência fiscal com carimbo

Identidade própria, nascida do objeto do produto: conferir uma nota antes de emitir, como quem carimba uma ficha. Papel pautado, tinta grafite, carimbo vermelho de vigência e selo verde de valor conferido. Nada de paleta de consultoria, nada de painel genérico recolordido.

## Referências criativas consideradas

Antes de codar foram consultadas as referências obrigatórias do programa: Henry Desroches, Ines Cherif, Bruno Arizio, Luis Bizarro, David Heckhoff, ITom, Naresh Khatri, Jay Perry, GSAP ScrollTrigger, Lenis, Three.js, OGL e as skills oil-ui, superdesign-skill, ui-craft e designtaste, além da baseline, do arsenal e da skill interna de auditoria de interface, que manda sobre as externas.

| Decisão | Referência | Uso |
| --- | --- | --- |
| Identidade de documento conferido, com carimbo como objeto assinatura | Bruno Arizio e David Heckhoff, pela direção editorial forte | Adaptado: carimbo de vigência rotacionado sobre a ficha, sem copiar obra nem asset |
| Linha do tempo da transição como régua de leitura | Ines Cherif e Luis Bizarro, pela hierarquia tipográfica | Adaptado: quatro marcos com data grande e explicação curta |
| Movimento contido e funcional | GSAP ScrollTrigger e Lenis avaliados | Rejeitado nesta página: consulta fiscal pede resposta imediata e peso baixo; movimento fica na transição de estado e no carimbo, com movimento reduzido respeitado |
| Cena 3D ou WebGL | Three.js e OGL avaliados | Rejeitado: não serve ao tipo de interface e custaria performance de celular sem ganho de compreensão |
| Grade editorial e respiro | Henry Desroches, ITom, Naresh Khatri e Jay Perry | Adaptado: título serifado grande, ficha e resposta lado a lado no desktop e empilhadas no celular |

Anti-referências: painel genérico de cartões brancos flutuantes, gradiente roxo de molde, talão de caixa com régua de tempo de outro projeto do programa e qualquer paleta de consultoria.

Licenças: nenhuma obra, fonte ou asset externo foi copiado. Tipografia do sistema, sem fonte baixada. Bibliotecas de movimento e 3D foram avaliadas e não entraram, logo sem licença a registrar além da decisão.

## Stack justificada

HTML, CSS e JavaScript puros, comparados com Astro e Vite: a demo é uma ficha de consulta com núcleo espelhado da API e contrato testado entre demo, API e CLI. Astro ou Vite trariam build, dependência e peso sem ganho para uma página estática de consulta; GSAP, Lenis, Three.js e OGL foram rejeitados pelo tipo de interface, não por teto criativo. A escolha mantém a demo abaixo do orçamento, funciona sem JavaScript para leitura do conteúdo principal e degrada sem WebGL por não usar WebGL.

Orçamento de celular declarado: JavaScript inicial até 200 KB gzip, CSS até 50 KB gzip, fontes zero por usar tipografia do sistema, imagem principal de celular até 200 KB, LCP até 2,5 segundos, CLS até 0,1 e INP até 200 milissegundos em celular intermediário, medidos pelo orçamento executável e pelo QA visual.

## Sistema visual

Tokens em `demo/styles.css`: papel `#faf5ea`, ficha `#fffdf6`, tinta `#23202a`, carimbo `#9e2b25`, selo `#1e6b52`, linha `#d8cdb4`. Título serifado do sistema, texto sans do sistema e número monoespaçado. Hierarquia com um título dominante, ficha de entrada à esquerda e resposta carimbada à direita, linhas pontilhadas de conferência e JSON da mesma resposta para quem integra.

Estados completos: carregando com `aria-busy`, vazio fora do recorte sem alíquota inventada, erro com alerta preservando o digitado, sucesso calculado, foco visível, hover e active nos botões e alvo de toque de pelo menos 44 por 44 pixels. Responsivo de 320 a 1920 pixels, sem rolagem horizontal, conferido pelo QA visual nas larguras da matriz e por capturas olhadas em desktop, tablet e celular.

## Passada ESP-01 a ESP-07 de 2026-12-23, UX e front (ESP-03 e ESP-04)

Mapa de jornada (Gibbons, Nielsen Norman Group): ator, desenvolvedor de emissor ou contador conferindo a regra. Fases: abrir a demo ou chamar a API; informar regime, documento, operacao e data; ler aliquota, destaque e fonte; assinar o webhook. Pontos de dor e oportunidade: dor maior na duvida se o recorte cobre o caso; alivio no nulo com motivo em vez de numero chutado. Sem evidencia inventada: jornada desenhada do fluxo real do produto, a validar com quem usa.

Percurso cognitivo (Nielsen Norman Group) da tarefa principal, consultar a aliquota de um recorte e conferir a fonte, com as quatro perguntas em cada passo: a pessoa tenta alcancar o efeito certo; percebe que a acao esta disponivel; associa a acao ao efeito; entende o retorno e sabe que avancou. Falha em qualquer pergunta reprova o passo e corrige antes de fechar o fluxo; o fluxo atual responde as quatro com rotulo em pt-BR, alvo de toque e retorno de estado visivel, conferido contra a interface existente nesta passada.

Divulgacao progressiva em dois niveis: a ficha mostra aliquota, destaque e vigencia; fonte completa e metodologia abrem sob demanda. Sobreposicao nao modal: a demo nao tem menu ou dica flutuante; quando houver, Popover API nativa com popovertarget e Escape, com alternativa em fluxo. Card sorting e tree testing: N/A sem navegacao a fechar, a demo e uma ficha unica.

Camadas de cascata CSS (MDN): ordem de camadas declarada uma unica vez na folha de entrada e regra de projeto dentro de camada nomeada, aplicado nesta passada; estilo fora de camada so com justificativa registrada aqui, e nao ha CSS de terceiro nesta interface. View Transitions e bfcache: progressive enhancement sem quebrar o fluxo, nenhum dos dois e requisito da tarefa principal; pagina estatica ou de uma tela nao ganha transicao que esconda estado.
