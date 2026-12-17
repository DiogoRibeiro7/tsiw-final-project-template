// Passwords (scrypt from Node) and JWT tokens.
// The hash format is the same as in the Python API: scrypt$N$r$p$salt_hex$hash_hex.
import { randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';
import jwt from 'jsonwebtoken';

const N = 2 ** 14;
const R = 8;
const P = 1;
const LENGTH = 64;

export function hashPassword(password) {
  const salt = randomBytes(16);
  const derived = scryptSync(password, salt, LENGTH, { N, r: R, p: P });
  return `scrypt$${N}$${R}$${P}$${salt.toString('hex')}$${derived.toString('hex')}`;
}

export function verifyPassword(password, stored) {
  const parts = stored.split('$');
  if (parts.length !== 6) return false;
  const [, n, r, p, salt, expected] = parts;
  const expectedBytes = Buffer.from(expected, 'hex');
  const derived = scryptSync(password, Buffer.from(salt, 'hex'), expectedBytes.length, {
    N: Number(n),
    r: Number(r),
    p: Number(p),
  });
  return timingSafeEqual(derived, expectedBytes);
}

export function issueToken(userId, role, { secretKey, tokenMinutes }) {
  return jwt.sign({ sub: String(userId), role }, secretKey, {
    algorithm: 'HS256',
    expiresIn: `${tokenMinutes}m`,
  });
}

// Returns the content of the token, or throws if it is invalid or expired.
export function readToken(token, secretKey) {
  return jwt.verify(token, secretKey, { algorithms: ['HS256'] });
}
