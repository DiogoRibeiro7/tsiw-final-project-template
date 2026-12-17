# API em JavaScript. Construída a partir da raiz do repositório:
#   docker build -f api-javascript/Dockerfile .
FROM node:22-slim

ENV NODE_ENV=production \
    FICHEIRO_TIPOS_TAREFA=/srv/contrato/tipos_tarefa.json
WORKDIR /srv

COPY contrato /srv/contrato
COPY api-javascript/package.json api-javascript/package-lock.json /srv/api-javascript/
WORKDIR /srv/api-javascript
RUN npm ci --omit=dev
COPY api-javascript /srv/api-javascript

EXPOSE 8000
CMD ["sh", "-c", "npm run migrar && npm start"]
