// Authentication: checks the token and the roles, used as a preHandler in the routes.
import * as usersRepo from '../repositories/users.js';
import { readToken } from '../services/security.js';

export class HttpError extends Error {
  constructor(code, detail) {
    super(detail);
    this.statusCode = code;
  }
}

export function createAuth(db, config) {
  async function currentUser(request) {
    const header = request.headers.authorization ?? '';
    const [scheme, token] = header.split(' ');
    if (scheme !== 'Bearer' || !token) throw new HttpError(401, 'Missing or invalid token');
    let payload;
    try {
      payload = readToken(token, config.secretKey);
    } catch {
      throw new HttpError(401, 'Missing or invalid token');
    }
    const user = await usersRepo.byId(db, Number(payload.sub));
    if (!user) throw new HttpError(401, 'Missing or invalid token');
    request.user = user;
  }

  function requireRole(role) {
    return async (request) => {
      await currentUser(request);
      if (request.user.role !== role) throw new HttpError(403, 'Not allowed');
    };
  }

  return { currentUser, requireRole };
}
