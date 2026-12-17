// Palavras-passe (scrypt do Node) e tokens JWT.
// O formato do hash é igual ao da API em Python: scrypt$N$r$p$sal_hex$hash_hex.
import { randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';
import jwt from 'jsonwebtoken';

const N = 2 ** 14;
const R = 8;
const P = 1;
const TAMANHO = 64;

export function gerarHash(palavraPasse) {
  const sal = randomBytes(16);
  const derivada = scryptSync(palavraPasse, sal, TAMANHO, { N, r: R, p: P });
  return `scrypt$${N}$${R}$${P}$${sal.toString('hex')}$${derivada.toString('hex')}`;
}

export function verificar(palavraPasse, guardado) {
  const partes = guardado.split('$');
  if (partes.length !== 6) return false;
  const [, n, r, p, sal, esperado] = partes;
  const esperadoBytes = Buffer.from(esperado, 'hex');
  const derivada = scryptSync(palavraPasse, Buffer.from(sal, 'hex'), esperadoBytes.length, {
    N: Number(n),
    r: Number(r),
    p: Number(p),
  });
  return timingSafeEqual(derivada, esperadoBytes);
}

export function emitirToken(utilizadorId, papel, { chaveSecreta, minutosToken }) {
  return jwt.sign({ sub: String(utilizadorId), papel }, chaveSecreta, {
    algorithm: 'HS256',
    expiresIn: `${minutosToken}m`,
  });
}

// Devolve o conteúdo do token ou lança um erro se for inválido ou tiver expirado.
export function lerToken(token, chaveSecreta) {
  return jwt.verify(token, chaveSecreta, { algorithms: ['HS256'] });
}
