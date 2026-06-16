from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError
from app.models.produto import Produto
from app.schemas.produto_schema import ProdutoCreate


def criar_produto(db: Session, produto: ProdutoCreate) -> Produto:
    novo_produto = Produto(**produto.model_dump())
    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)
    return novo_produto


def listar_produtos(
    db: Session,
    limit: int,
    offset: int,
    nome: str | None = None,
    estoque_min: int | None = None
) -> list[Produto]:
    query = db.query(Produto)

    if nome:
        query = query.filter(Produto.nome.ilike(f"%{nome}%"))

    if estoque_min is not None:
        query = query.filter(Produto.estoque >= estoque_min)

    return query.offset(offset).limit(limit).all()


def buscar_produto_obrigatorio(db: Session, produto_id: int) -> Produto:
    produto = db.query(Produto).filter(Produto.id == produto_id).first()
    if not produto:
        raise BusinessError(
            status_code=404,
            error="PRODUCT_NOT_FOUND",
            message="Produto nao encontrado.",
            details={"produto_id": produto_id}
        )
    return produto
