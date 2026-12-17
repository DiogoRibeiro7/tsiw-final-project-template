# Aplicação web

O framework é livre (React, Vue, Svelte, Angular ou páginas servidas pelo backend).

Requisitos mínimos:

- Autenticação contra `POST /api/v1/auth/token`, com o token guardado em memória e enviado no cabeçalho `Authorization: Bearer`.
- Operar o sistema: lançar tarefas, acompanhar o estado e ver os resultados.
- Visualizar os resultados da experiência (tabelas e gráficos com intervalos de confiança).
- Cumprir as WCAG 2.2 de nível AA nas páginas principais, verificado com o axe-core.

A API está descrita em `http://localhost:8000/openapi.json`. Gerar o cliente a partir desta especificação (por exemplo, com `openapi-typescript`) em vez de escrever os pedidos à mão, para que uma mudança na API apareça como erro de compilação.
