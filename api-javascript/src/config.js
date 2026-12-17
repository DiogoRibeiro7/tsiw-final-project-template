// Configuração lida de variáveis de ambiente (ver .env.example na raiz).
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));

// Contrato partilhado com o worker. Por omissão, contrato/tipos_tarefa.json na raiz do repositório.
const ficheiroTipos =
  process.env.FICHEIRO_TIPOS_TAREFA ?? path.resolve(aqui, '../../contrato/tipos_tarefa.json');

export const config = Object.freeze({
  databaseUrl: process.env.DATABASE_URL ?? 'postgresql://projeto:projeto@localhost:5432/projeto',
  chaveSecreta: process.env.CHAVE_SECRETA ?? 'apenas-para-desenvolvimento-mudar',
  minutosToken: Number(process.env.MINUTOS_TOKEN ?? 60),
  porta: Number(process.env.PORTA ?? 8000),
  tiposTarefa: new Set(JSON.parse(readFileSync(ficheiroTipos, 'utf8')).tipos),
});
