// Arranque do servidor HTTP. As migrações correm antes, com npm run migrar.
import { criarApp } from './app.js';
import { config } from './config.js';
import { criarPool } from './db.js';

const db = criarPool(config.databaseUrl);
const app = await criarApp({ db, config, logger: true });

const terminar = async () => {
  await app.close();
  await db.end();
  process.exit(0);
};
process.on('SIGTERM', terminar);
process.on('SIGINT', terminar);

await app.listen({ host: '0.0.0.0', port: config.porta });
