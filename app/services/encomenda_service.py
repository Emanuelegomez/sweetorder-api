from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError
from app.models.encomenda import Encomenda
from app.models.item_encomenda import ItemEncomenda
from app.models.produto import Produto
from app.schemas.encomenda_schema import EncomendaCreate, StatusEncomenda
from app.services.cliente_service import buscar_cliente_obrigatorio
from app.services.produto_service import buscar_produto_obrigatorio


TRANSICOES_VALIDAS = {
    "rascunho": ["confirmada", "cancelada"],
    "confirmada": ["em_preparo", "cancelada"],
    "em_preparo": ["entregue"],
    "entregue": [],
    "cancelada": []
}


def validar_estoque(produto: Produto, quantidade: int) -> None:
    if produto.estoque < quantidade:
        raise BusinessError(
            status_code=400,
            error="INSUFFICIENT_STOCK",
            message="Estoque insuficiente para o produto solicitado.",
            details={
                "produto_id": produto.id,
                "produto": produto.nome,
                "estoque_atual": produto.estoque,
                "quantidade_solicitada": quantidade
            }
        )


def criar_encomenda(db: Session, encomenda: EncomendaCreate) -> Encomenda:
    buscar_cliente_obrigatorio(db, encomenda.cliente_id)

    nova_encomenda = Encomenda(
        cliente_id=encomenda.cliente_id,
        status=StatusEncomenda.RASCUNHO.value,
        total=0.0
    )
    db.add(nova_encomenda)
    db.flush()

    total = 0.0

    for item in encomenda.itens:
        produto = buscar_produto_obrigatorio(db, item.produto_id)
        validar_estoque(produto, item.quantidade)

        item_encomenda = ItemEncomenda(
            encomenda_id=nova_encomenda.id,
            produto_id=item.produto_id,
            quantidade=item.quantidade,
            preco_unitario=produto.preco
        )
        db.add(item_encomenda)

        produto.estoque -= item.quantidade
        total += item.quantidade * produto.preco

    if total <= 0:
        raise BusinessError(
            status_code=400,
            error="INVALID_ORDER_TOTAL",
            message="O total da encomenda deve ser maior que zero.",
            details={"total": total}
        )

    nova_encomenda.total = total
    db.commit()
    db.refresh(nova_encomenda)
    return nova_encomenda


def listar_encomendas(
    db: Session,
    limit: int,
    offset: int,
    status: StatusEncomenda | None = None
) -> list[Encomenda]:
    query = db.query(Encomenda)

    if status:
        query = query.filter(Encomenda.status == status.value)

    return query.offset(offset).limit(limit).all()


def atualizar_status(db: Session, encomenda_id: int, novo_status: StatusEncomenda) -> Encomenda:
    encomenda = db.query(Encomenda).filter(Encomenda.id == encomenda_id).first()
    if not encomenda:
        raise BusinessError(
            status_code=404,
            error="ORDER_NOT_FOUND",
            message="Encomenda nao encontrada.",
            details={"encomenda_id": encomenda_id}
        )

    status_atual = encomenda.status.value if hasattr(encomenda.status, "value") else encomenda.status
    proximo_status = novo_status.value

    if proximo_status not in TRANSICOES_VALIDAS.get(status_atual, []):
        raise BusinessError(
            status_code=400,
            error="INVALID_ORDER_STATUS_TRANSITION",
            message="Transicao de status nao permitida para esta encomenda.",
            details={
                "status_atual": status_atual,
                "status_solicitado": proximo_status,
                "status_permitidos": TRANSICOES_VALIDAS.get(status_atual, [])
            }
        )

    encomenda.status = proximo_status
    db.commit()
    db.refresh(encomenda)
    return encomenda
