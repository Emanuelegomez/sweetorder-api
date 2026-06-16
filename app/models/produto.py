from sqlalchemy import CheckConstraint, Column, Float, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base

class Produto(Base):
    __tablename__ = "produtos"
    __table_args__ = (
        CheckConstraint("preco > 0", name="ck_produtos_preco_positivo"),
        CheckConstraint("estoque >= 0", name="ck_produtos_estoque_nao_negativo"),
    )

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(String(255), nullable=True)
    preco = Column(Float, nullable=False)
    estoque = Column(Integer, nullable=False, default=0)

    itens = relationship("ItemEncomenda", back_populates="produto")

    def __repr__(self) -> str:
        return f"<Produto {self.nome} - R${self.preco}>"
