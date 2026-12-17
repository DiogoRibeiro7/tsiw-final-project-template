# JavaScript API. Built from the root of the repository:
#   docker build -f api-javascript/Dockerfile .
FROM node:22-slim

ENV NODE_ENV=production \
    TASK_TYPES_FILE=/srv/contract/task_types.json
WORKDIR /srv

COPY contract /srv/contract
COPY api-javascript/package.json api-javascript/package-lock.json /srv/api-javascript/
WORKDIR /srv/api-javascript
RUN npm ci --omit=dev
COPY api-javascript /srv/api-javascript

EXPOSE 8000
CMD ["sh", "-c", "npm run migrate && npm start"]
