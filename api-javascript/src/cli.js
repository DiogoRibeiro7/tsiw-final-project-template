// Cria um utilizador a partir da linha de comandos (por exemplo, o primeiro administrador).
// Uso: npm run criar-utilizador -- --email admin@exemplo.pt --papel administrador
// A palavra-passe é lida da variável PALAVRA_PASSE ou pedida no terminal.
import { createInterface } from 'node:readline/promises';
import { parseArgs } from 'node:util';

import { config } from './config.js';
import { criarPool } from './db.js';
import * as repo from './repositorios/utilizadores.js';
import { gerarHash } from './servicos/seguranca.js';

const { values } = parseArgs({
  options: {
    email: { type: 'string' },
    papel: { type: 'string', default: 'utilizador' },
  },
});
if (!values.email || !['administrador', 'utilizador'].includes(values.papel)) {
  console.error('Uso: --email <email> [--papel administrador|utilizador]');
  process.exit(2);
}

let palavraPasse = process.env.PALAVRA_PASSE;
if (!palavraPasse) {
  const terminal = createInterface({ input: process.stdin, output: process.stdout });
  palavraPasse = await terminal.question('Palavra-passe: ');
  terminal.close();
}

const db = criarPool(config.databaseUrl);
try {
  if (await repo.porEmail(db, values.email)) {
    console.log('Já existe um utilizador com esse email.');
  } else {
    await repo.criar(db, {
      email: values.email,
      hashPalavraPasse: gerarHash(palavraPasse),
      papel: values.papel,
    });
    console.log(`Utilizador ${values.email} criado com o papel ${values.papel}.`);
  }
} finally {
  await db.end();
}
