# Web application

The framework is your choice (React, Vue, Svelte, Angular or pages served by the backend).

The requirements of the web application are in the student guide and in your project sheet. This is a sensible starting point:

- Authentication against `POST /api/v1/auth/token`, with the token kept in memory and sent in the `Authorization: Bearer` header.
- Operate the system: launch tasks, follow their status and see the results.
- Visualize the results of the experiment (tables and charts with confidence intervals).
- Aim for WCAG 2.2 level AA on the main pages, checked with axe-core.

The API is described at `http://localhost:8000/openapi.json`. Generate the client from this specification (for example, with `openapi-typescript`) instead of writing the requests by hand, so that a change in the API shows up as a compilation error.
