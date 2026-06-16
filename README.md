# Sistema de Gestao de Encomendas de Doces

API REST em FastAPI para controlar clientes, produtos, estoque e encomendas de uma confeitaria.

## Dominio

O dominio escolhido foi uma confeitaria que recebe encomendas de doces. A complexidade vem do controle de estoque, do ciclo de vida da encomenda e do calculo do total a partir dos itens.

## Entidades

### Cliente

Representa quem faz encomendas.

| Atributo | Tipo | Obrigatorio | Constraints |
| --- | --- | --- | --- |
| id | inteiro | sim | chave primaria |
| nome | texto | sim | maximo 100 caracteres |
| telefone | texto | sim | maximo 20 caracteres |
| email | texto | sim | unico, email valido |

Relacionamento: um cliente pode possuir muitas encomendas. A encomenda sempre pertence a um cliente existente.

### Produto

Representa um doce vendido pela confeitaria.

| Atributo | Tipo | Obrigatorio | Constraints |
| --- | --- | --- | --- |
| id | inteiro | sim | chave primaria |
| nome | texto | sim | maximo 100 caracteres |
| descricao | texto | nao | maximo 255 caracteres |
| preco | decimal | sim | maior que zero |
| estoque | inteiro | sim | maior ou igual a zero |

Relacionamento: um produto pode aparecer em muitos itens de encomenda.

### Encomenda

Representa o pedido feito por um cliente.

| Atributo | Tipo | Obrigatorio | Constraints |
| --- | --- | --- | --- |
| id | inteiro | sim | chave primaria |
| cliente_id | inteiro | sim | chave estrangeira para Cliente |
| data_criacao | data/hora | sim | preenchida automaticamente |
| status | enum | sim | segue maquina de estados |
| total | decimal | sim | calculado pelos itens |

Relacionamento: uma encomenda possui varios itens e pertence a um cliente.

### ItemEncomenda

Representa cada produto dentro de uma encomenda.

| Atributo | Tipo | Obrigatorio | Constraints |
| --- | --- | --- | --- |
| id | inteiro | sim | chave primaria |
| encomenda_id | inteiro | sim | chave estrangeira para Encomenda |
| produto_id | inteiro | sim | chave estrangeira para Produto |
| quantidade | inteiro | sim | maior que zero |
| preco_unitario | decimal | sim | maior que zero, copia o preco no momento da compra |

Relacionamento: liga encomendas e produtos, permitindo N para N com atributos proprios.

## Diagrama ER

```text
Cliente (1) -------- (N) Encomenda
Encomenda (1) ------ (N) ItemEncomenda
Produto (1) -------- (N) ItemEncomenda
```

## Maquina de Estados

```text
rascunho -> confirmada -> em_preparo -> entregue
rascunho -> cancelada
confirmada -> cancelada
```

Estados terminais: `entregue` e `cancelada`. Nao faz sentido retornar deles porque representam encerramento operacional ou desistência definitiva da encomenda.

## Regras de Negocio

### RN-001: Cliente deve existir

Gatilho: ao criar encomenda.

Pre-condicao: `cliente_id` informado no payload.

Acao: buscar o cliente antes de criar a encomenda.

Violacao: HTTP 404.

```json
{
  "error": "CUSTOMER_NOT_FOUND",
  "message": "Cliente nao encontrado.",
  "details": { "cliente_id": 999 }
}
```

### RN-002: Produto deve existir

Gatilho: ao criar encomenda.

Pre-condicao: cada item deve apontar para um produto cadastrado.

Acao: buscar cada produto antes de criar o item.

Violacao: HTTP 404 com `PRODUCT_NOT_FOUND`.

### RN-003: Estoque deve ser suficiente

Gatilho: ao criar encomenda.

Pre-condicao: produto existe e quantidade solicitada e maior que zero.

Acao: comparar estoque atual com quantidade solicitada.

Violacao: HTTP 400 com `INSUFFICIENT_STOCK` e detalhes de estoque atual.

### RN-004: Estoque e total sao atualizados na criacao

Gatilho: criacao valida de encomenda.

Pre-condicao: todos os itens sao validos.

Acao: reduzir o estoque de cada produto e calcular `total = soma(quantidade * preco_unitario)`.

Violacao: HTTP 400 com `INVALID_ORDER_TOTAL` se o total calculado nao for positivo.

### RN-005: Transicao de status deve respeitar o fluxo

Gatilho: `PATCH /encomendas/{id}/status`.

Pre-condicao: encomenda existe e nao esta em estado terminal incompatível.

Acao: validar o novo status contra a tabela de transicoes permitidas.

Violacao: HTTP 400.

```json
{
  "error": "INVALID_ORDER_STATUS_TRANSITION",
  "message": "Transicao de status nao permitida para esta encomenda.",
  "details": {
    "status_atual": "rascunho",
    "status_solicitado": "entregue",
    "status_permitidos": ["confirmada", "cancelada"]
  }
}
```

### RN-006: Email de cliente deve ser unico

Gatilho: ao cadastrar cliente.

Pre-condicao: email informado e valido.

Acao: verificar se ja existe cliente com o mesmo email.

Violacao: HTTP 400 com `CUSTOMER_EMAIL_ALREADY_EXISTS`.

## Cenarios de Borda

1. Estoque igual a zero impede novas vendas, pois `INSUFFICIENT_STOCK` e retornado.
2. Encomendas em `entregue` ou `cancelada` nao aceitam novas transicoes.
3. Encomenda sem itens e recusada no schema Pydantic.
4. Produto repetido no mesmo payload e recusado para evitar baixa duplicada ambigua.
5. Preco e estoque possuem constraints tambem no banco para proteger a consistencia fora da API.

## Decisoes de Design

As regras que dependem do banco ficaram na camada `services`, porque precisam consultar entidades existentes e aplicar efeitos como baixa de estoque. Validators do Pydantic foram usados para regras locais do payload, como quantidade positiva e lista de itens nao vazia.

`ItemEncomenda` foi modelado como entidade propria, e nao apenas uma lista de IDs, porque guarda `quantidade`, `preco_unitario` e permite calcular `subtotal`.

A migration 2 adiciona constraints e indice em produto porque o dominio passou a exigir busca filtrada por nome e protecao contra estoque/preco invalidos no banco. A migration 3 adiciona base para historico de status e constraints de itens, justificando auditoria de transicoes.

Em uma race condition de dois usuarios comprando o ultimo item ao mesmo tempo, a solucao ideal seria bloquear a linha do produto durante a criacao da encomenda ou usar transacao com isolamento adequado. A implementacao atual valida no service e protege estoque negativo com constraint, mas em producao eu explicaria a necessidade de `SELECT FOR UPDATE` no Postgres.

## Endpoints

- `GET /`
- `POST /clientes/`
- `GET /clientes/?limit=100&offset=0`
- `POST /produtos/`
- `GET /produtos/?nome=brig&estoque_min=1&limit=100&offset=0`
- `GET /produtos/{produto_id}`
- `POST /encomendas/`
- `GET /encomendas/?status=confirmada&limit=100&offset=0`
- `PATCH /encomendas/{encomenda_id}/status?status=confirmada`

## Como Executar

```bash
docker compose up --build
```

Documentacao interativa:

```text
http://localhost:8000/docs
```

## Testes

```bash
pytest
```

No container:

```bash
docker compose run api pytest
```

## Variaveis de Ambiente

Veja `.env.example`.

- `DATABASE_URL`
- `SECRET_KEY`
- `PORT`

## Migrations

O projeto possui 3 migrations incrementais:

1. `001_estrutura_inicial.py`: cria tabelas principais.
2. `002_indices_e_constraints_de_estoque.py`: adiciona constraints e indice de busca.
3. `003_historico_status_encomenda.py`: adiciona tabela de historico e constraints dos itens.

Comandos uteis:

```bash
alembic upgrade head
alembic downgrade -1
```
