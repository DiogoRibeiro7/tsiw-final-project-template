// Creates a user from the command line (for example, the first administrator).
// Usage: npm run create-user -- --email admin@example.com --role admin
// The password is read from the USER_PASSWORD variable or asked for in the terminal.
import { createInterface } from 'node:readline/promises';
import { parseArgs } from 'node:util';

import { config } from './config.js';
import { createPool } from './db.js';
import * as repo from './repositories/users.js';
import { hashPassword } from './services/security.js';

const { values } = parseArgs({
  options: {
    email: { type: 'string' },
    role: { type: 'string', default: 'user' },
  },
});
if (!values.email || !['admin', 'user'].includes(values.role)) {
  console.error('Usage: --email <email> [--role admin|user]');
  process.exit(2);
}

let password = process.env.USER_PASSWORD;
if (!password) {
  const terminal = createInterface({ input: process.stdin, output: process.stdout });
  password = await terminal.question('Password: ');
  terminal.close();
}

const db = createPool(config.databaseUrl);
try {
  if (await repo.byEmail(db, values.email)) {
    console.log('There is already a user with that email.');
  } else {
    await repo.create(db, {
      email: values.email,
      passwordHash: hashPassword(password),
      role: values.role,
    });
    console.log(`User ${values.email} created with the role ${values.role}.`);
  }
} finally {
  await db.end();
}
