// Testes das palavras-passe e dos tokens (não precisam de base de dados).
import assert from 'node:assert/strict';
import { test } from 'node:test';

import { emitirToken, gerarHash, lerToken, verificar } from '../src/servicos/seguranca.js';

// Hash gerado pela API em Python (hashlib.scrypt) para a palavra-passe "palavra-secreta".
// Garante que um utilizador criado por uma variante consegue entrar pela outra.
const HASH_PYTHON =
  'scrypt$16384$8$1$00112233445566778899aabbccddeeff$' +
  '819ab6a8af045f875c3631f16037b7ab14d2580102a3a7cda37df40160d82341' +
  'db4c6fbe4f513d2e9c3bcac6278492c16f96750d9b119eac3363602ee7067812';

test('hash gerado em JavaScript verifica a palavra-passe certa e rejeita a errada', () => {
  const guardado = gerarHash('palavra-secreta');
  assert.match(guardado, /^scrypt\$16384\$8\$1\$[0-9a-f]{32}\$[0-9a-f]{128}$/);
  assert.equal(verificar('palavra-secreta', guardado), true);
  assert.equal(verificar('outra', guardado), false);
});

test('hash gerado pela API em Python é aceite', () => {
  assert.equal(verificar('palavra-secreta', HASH_PYTHON), true);
  assert.equal(verificar('palavra-errada', HASH_PYTHON), false);
});

test('hash mal formado é rejeitado sem erro', () => {
  assert.equal(verificar('x', 'nao-e-um-hash'), false);
});

test('token tem sub em texto e papel, e falha com outra chave', () => {
  const config = { chaveSecreta: 'chave-de-teste', minutosToken: 5 };
  const dados = lerToken(emitirToken(7, 'administrador', config), config.chaveSecreta);
  assert.equal(dados.sub, '7');
  assert.equal(dados.papel, 'administrador');
  assert.throws(() => lerToken(emitirToken(7, 'utilizador', config), 'outra-chave'));
});
