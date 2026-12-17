# Contrato entre a API e o worker

A API (em Python ou em JavaScript) e o worker (sempre em Python, porque executa o pacote de Data Science) não se chamam diretamente. Comunicam através da tabela `tarefas` na base de dados. Este ficheiro descreve esse contrato. Qualquer mudança aqui obriga a mudar as migrações da API, o worker e os testes ao mesmo tempo.

## Tipos de tarefa

`tipos_tarefa.json` lista os tipos que a API aceita. O worker tem um teste que falha se o seu registo de executores não coincidir com esta lista. Para acrescentar um tipo:

1. escrever a função no pacote `ds`
2. registá-la em `worker/src/projeto_worker/executores.py`
3. acrescentar o nome a `tipos_tarefa.json`

## Tabela `utilizadores`

| Coluna | Tipo | Notas |
|---|---|---|
| `id` | inteiro, chave primária | |
| `email` | texto (255), único | |
| `hash_palavra_passe` | texto (255) | formato `scrypt$N$r$p$sal_hex$hash_hex`, igual nas duas APIs |
| `papel` | texto (20) | `administrador` ou `utilizador` |
| `criado_em` | data e hora com fuso | |

## Tabela `tarefas`

| Coluna | Tipo | Notas |
|---|---|---|
| `id` | inteiro, chave primária | |
| `tipo` | texto (100) | um dos tipos de `tipos_tarefa.json` |
| `parametros` | JSONB | parâmetros passados à função do pacote `ds` |
| `estado` | texto (20), indexado | `pendente`, `em_curso`, `concluida` ou `falhada` |
| `tentativas` | inteiro | incrementado pelo worker cada vez que reserva a tarefa |
| `max_tentativas` | inteiro | depois disto a tarefa fica `falhada` |
| `resultado` | JSONB, opcional | escrito pelo worker quando conclui |
| `erro` | texto, opcional | última mensagem de erro |
| `chave_idempotencia` | texto (100), único, opcional | o mesmo pedido com a mesma chave devolve a tarefa existente |
| `dono_id` | inteiro, chave estrangeira para `utilizadores` | |
| `criada_em`, `atualizada_em` | data e hora com fuso | |

## Quem faz o quê

- **A API** cria utilizadores e tarefas (estado `pendente`) e lê o estado e o resultado.
- **O worker** reserva a tarefa pendente mais antiga com `FOR UPDATE SKIP LOCKED`, passa-a a `em_curso`, executa e escreve `concluida` com o resultado, ou volta a `pendente` com o erro (até `max_tentativas`, depois `falhada`).
- **As migrações** pertencem à API escolhida (Alembic em Python, node-pg-migrate em JavaScript). As duas criam exatamente o mesmo esquema, incluindo os valores por omissão na base de dados (`papel` = `utilizador`, `estado` = `pendente`, `tentativas` = 0, `max_tentativas` = 3, `parametros` = `{}` e as datas com `now()`).

## Como se verifica

- O teste do worker compara o registo de executores com `tipos_tarefa.json`.
- A API em JavaScript tem um teste que valida um hash de palavra-passe gerado pela API em Python.
- `scripts/teste_ponta_a_ponta.sh python|javascript` aplica as migrações, sobe a API, cria uma tarefa por HTTP, corre o worker e confirma que a tarefa fica `concluida` com resultado. A CI de cada variante corre este teste.
