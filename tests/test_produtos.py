def test_criar_produto(client):
    response = client.post(
        "/produtos/",
        json={"nome": "Brigadeiro", "descricao": "Tradicional", "preco": 3.5, "estoque": 20}
    )

    assert response.status_code == 200
    assert response.json()["estoque"] == 20


def test_nao_permite_preco_invalido(client):
    response = client.post(
        "/produtos/",
        json={"nome": "Beijinho", "descricao": None, "preco": 0, "estoque": 10}
    )

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"


def test_lista_produtos_com_filtro_e_paginacao(client):
    client.post("/produtos/", json={"nome": "Brigadeiro", "preco": 3.5, "estoque": 20})
    client.post("/produtos/", json={"nome": "Bolo de pote", "preco": 12.0, "estoque": 2})

    response = client.get("/produtos/?nome=brig&estoque_min=10&limit=1&offset=0")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["nome"] == "Brigadeiro"
