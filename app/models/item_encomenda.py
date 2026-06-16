from sqlalchemy import CheckConstraint, Column, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.core.database import Base

class ItemEncomenda(Base):
    __tablename__ = "itens_encomenda"
    __table_args__ = (
        CheckConstraint("quantidade > 0", name="ck_itens_quantidade_positiva"),
        CheckConstraint("preco_unitario > 0", name="ck_itens_preco_unitario_positivo"),
    )

    id = Column(Integer, primary_key=True, index=True)
    encomenda_id = Column(Integer, ForeignKey("encomendas.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    quantidade = Column(Integer, nullable=False)
    preco_unitario = Column(Float, nullable=False)

    encomenda = relationship("Encomenda", back_populates="itens")
    produto = relationship("Produto", back_populates="itens")

    @property
    def subtotal(self) -> float:
        return self.quantidade * self.preco_unitario
