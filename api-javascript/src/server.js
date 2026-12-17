// Starts the HTTP server. The migrations run before it, with npm run migrate.
import { createApp } from './app.js';
import { config } from './config.js';
import { createPool } from './db.js';

const db = createPool(config.databaseUrl);
const app = await createApp({ db, config, logger: true });

const shutdown = async () => {
  await app.close();
  await db.end();
  process.exit(0);
};
process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);

await app.listen({ host: '0.0.0.0', port: config.port });
