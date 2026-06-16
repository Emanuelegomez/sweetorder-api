def criar_cliente(client):
    response = client.post(
        "/clientes/",
        json={"nome": "Ana", "telefone": "11911112222", "email": "ana@email.com"}
    )
    return response.json()


def criar_produto(client, estoque=10):
    response = client.post(
        "/produtos/",
        json={"nome": "Cupcake", "descricao": "Chocolate", "preco": 8.0, "estoque": estoque}
    )
    return response.json()


def test_criar_encomenda_calcula_total_e_baixa_estoque(client):
    cliente = criar_cliente(client)
    produto = criar_produto(client, estoque=10)

    response = client.post(
        "/encomendas/",
        json={"cliente_id": cliente["id"], "itens": [{"produto_id": produto["id"], "quantidade": 3}]}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 24.0

    produto_atualizado = client.get(f"/produtos/{produto['id']}").json()
    assert produto_atualizado["estoque"] == 7


def test_nao_cria_encomenda_para_cliente_inexistente(client):
    produto = criar_produto(client)

    response = client.post(
        "/encomendas/",
        json={"cliente_id": 999, "itens": [{"produto_id": produto["id"], "quantidade": 1}]}
    )

    assert response.status_code == 404
    assert response.json()["error"] == "CUSTOMER_NOT_FOUND"


def test_nao_cria_encomenda_com_estoque_insuficiente(client):
    cliente = criar_cliente(client)
    produto = criar_produto(client, estoque=1)

    response = client.post(
        "/encomendas/",
        json={"cliente_id": cliente["id"], "itens": [{"produto_id": produto["id"], "quantidade": 2}]}
    )

    assert response.status_code == 400
    assert response.json()["error"] == "INSUFFICIENT_STOCK"


def test_nao_permite_encomenda_sem_itens(client):
    cliente = criar_cliente(client)

    response = client.post("/encomendas/", json={"cliente_id": cliente["id"], "itens": []})

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"


def test_transicao_de_status_valida(client):
    cliente = criar_cliente(client)
    produto = criar_produto(client)
    encomenda = client.post(
        "/encomendas/",
        json={"cliente_id": cliente["id"], "itens": [{"produto_id": produto["id"], "quantidade": 1}]}
    ).json()

    response = client.patch(f"/encomendas/{encomenda['id']}/status?status=confirmada")

    assert response.status_code == 200
    assert response.json()["status"] == "confirmada"


def test_bloqueia_transicao_de_status_invalida(client):
    cliente = criar_cliente(client)
    produto = criar_produto(client)
    encomenda = client.post(
        "/encomendas/",
        json={"cliente_id": cliente["id"], "itens": [{"produto_id": produto["id"], "quantidade": 1}]}
    ).json()

    response = client.patch(f"/encomendas/{encomenda['id']}/status?status=entregue")

    assert response.status_code == 400
    assert response.json()["error"] == "INVALID_ORDER_STATUS_TRANSITION"


def test_lista_encomendas_com_filtro_status(client):
    cliente = criar_cliente(client)
    produto = criar_produto(client)
    encomenda = client.post(
        "/encomendas/",
        json={"cliente_id": cliente["id"], "itens": [{"produto_id": produto["id"], "quantidade": 1}]}
    ).json()
    client.patch(f"/encomendas/{encomenda['id']}/status?status=confirmada")

    response = client.get("/encomendas/?status=confirmada&limit=10&offset=0")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "confirmada"
