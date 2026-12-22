# Performance

Orçamento executável em `scripts/perf_budget.py`: demo inteira abaixo
de 60 KB gzip (HTML, CSS e JS, sem fonte baixada), núcleo com p95
abaixo de 50 ms em 500 consultas. Orçamento de celular declarado em
`docs/DESIGN.md`: JavaScript inicial até 200 KB gzip, CSS até 50 KB
gzip, fontes zero, imagem principal de celular até 200 KB, LCP até
2,5 segundos, CLS até 0,1 e INP até 200 milissegundos. Carga HTTP
opcional em `tests/carga.k6.js` com limiar de p95 abaixo de 300 ms e
falha abaixo de 1 por cento. A API é sem estado e sem banco; o custo
dominante é validar a entrada.
