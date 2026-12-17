// Input and output schemas (they validate the requests and generate the OpenAPI specification).

export const tokenRequest = {
  type: 'object',
  required: ['email', 'password'],
  properties: { email: { type: 'string' }, password: { type: 'string' } },
};

export const tokenResponse = {
  type: 'object',
  properties: { access_token: { type: 'string' }, token_type: { type: 'string' } },
};

export const newUser = {
  type: 'object',
  required: ['email', 'password'],
  properties: {
    email: { type: 'string' },
    password: { type: 'string', minLength: 8 },
    role: { type: 'string', enum: ['admin', 'user'], default: 'user' },
  },
};

export const userOut = {
  type: 'object',
  properties: { id: { type: 'integer' }, email: { type: 'string' }, role: { type: 'string' } },
};

export const newTask = {
  type: 'object',
  required: ['type'],
  properties: {
    type: { type: 'string' },
    parameters: { type: 'object', additionalProperties: true, default: {} },
    idempotency_key: { type: ['string', 'null'], maxLength: 100 },
  },
};

export const taskOut = {
  type: 'object',
  properties: {
    id: { type: 'integer' },
    type: { type: 'string' },
    parameters: { type: 'object', additionalProperties: true },
    status: { type: 'string' },
    attempts: { type: 'integer' },
    result: { type: ['object', 'null'], additionalProperties: true },
    error: { type: ['string', 'null'] },
    created_at: { type: 'string', format: 'date-time' },
    updated_at: { type: 'string', format: 'date-time' },
  },
};

export const error = {
  type: 'object',
  properties: { detail: {} },
};
