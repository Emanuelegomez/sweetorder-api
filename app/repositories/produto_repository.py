from sqlalchemy.orm import Session
from app.models.produto import Produto

def buscar_por_id(db: Session, produto_id: int) -> Produto | None:
    return db.query(Produto).filter(Produto.id == produto_id).first()
