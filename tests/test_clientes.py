def test_criar_cliente(client):
    response = client.post(
        "/clientes/",
        json={"nome": "Maria", "telefone": "11999990000", "email": "maria@email.com"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "maria@email.com"


def test_nao_permite_email_duplicado(client):
    payload = {"nome": "Maria", "telefone": "11999990000", "email": "maria@email.com"}

    client.post("/clientes/", json=payload)
    response = client.post("/clientes/", json=payload)

    assert response.status_code == 400
    assert response.json()["error"] == "CUSTOMER_EMAIL_ALREADY_EXISTS"
