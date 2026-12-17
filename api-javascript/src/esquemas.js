// Esquemas de entrada e saída (validam os pedidos e geram a especificação OpenAPI).

export const pedidoToken = {
  type: 'object',
  required: ['email', 'palavra_passe'],
  properties: { email: { type: 'string' }, palavra_passe: { type: 'string' } },
};

export const respostaToken = {
  type: 'object',
  properties: { access_token: { type: 'string' }, token_type: { type: 'string' } },
};

export const novoUtilizador = {
  type: 'object',
  required: ['email', 'palavra_passe'],
  properties: {
    email: { type: 'string' },
    palavra_passe: { type: 'string', minLength: 8 },
    papel: { type: 'string', enum: ['administrador', 'utilizador'], default: 'utilizador' },
  },
};

export const utilizadorSaida = {
  type: 'object',
  properties: { id: { type: 'integer' }, email: { type: 'string' }, papel: { type: 'string' } },
};

export const novaTarefa = {
  type: 'object',
  required: ['tipo'],
  properties: {
    tipo: { type: 'string' },
    parametros: { type: 'object', additionalProperties: true, default: {} },
    chave_idempotencia: { type: ['string', 'null'], maxLength: 100 },
  },
};

export const tarefaSaida = {
  type: 'object',
  properties: {
    id: { type: 'integer' },
    tipo: { type: 'string' },
    parametros: { type: 'object', additionalProperties: true },
    estado: { type: 'string' },
    tentativas: { type: 'integer' },
    resultado: { type: ['object', 'null'], additionalProperties: true },
    erro: { type: ['string', 'null'] },
    criada_em: { type: 'string', format: 'date-time' },
    atualizada_em: { type: 'string', format: 'date-time' },
  },
};

export const erro = {
  type: 'object',
  properties: { detail: {} },
};
