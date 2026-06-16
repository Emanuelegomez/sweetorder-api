from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError
from app.models.cliente import Cliente
from app.schemas.cliente_schema import ClienteCreate


def criar_cliente(db: Session, cliente: ClienteCreate) -> Cliente:
    existente = db.query(Cliente).filter(Cliente.email == cliente.email).first()
    if existente:
        raise BusinessError(
            status_code=400,
            error="CUSTOMER_EMAIL_ALREADY_EXISTS",
            message="Ja existe um cliente cadastrado com este email.",
            details={"email": cliente.email}
        )

    novo_cliente = Cliente(**cliente.model_dump())
    db.add(novo_cliente)
    db.commit()
    db.refresh(novo_cliente)
    return novo_cliente


def listar_clientes(db: Session, limit: int, offset: int) -> list[Cliente]:
    return db.query(Cliente).offset(offset).limit(limit).all()


def buscar_cliente_obrigatorio(db: Session, cliente_id: int) -> Cliente:
    cliente = db.query(Cliente).filter(Cliente.id == cliente_id).first()
    if not cliente:
        raise BusinessError(
            status_code=404,
            error="CUSTOMER_NOT_FOUND",
            message="Cliente nao encontrado.",
            details={"cliente_id": cliente_id}
        )
    return cliente
