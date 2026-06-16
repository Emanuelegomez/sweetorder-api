
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base

class StatusEncomenda(str, enum.Enum):
    RASCUNHO = "rascunho"
    CONFIRMADA = "confirmada"
    EM_PREPARO = "em_preparo"
    ENTREGUE = "entregue"
    CANCELADA = "cancelada"

class Encomenda(Base):
    __tablename__ = "encomendas"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    data_criacao = Column(DateTime, default=datetime.now)
    status = Column(
        SQLEnum(
            StatusEncomenda,
            values_callable=lambda enum_cls: [status.value for status in enum_cls],
            name="statusencomenda"
        ),
        default=StatusEncomenda.RASCUNHO.value
    )
    total = Column(Float, default=0.0)

    cliente = relationship("Cliente", back_populates="encomendas")
    itens = relationship("ItemEncomenda", back_populates="encomenda", cascade="all, delete-orphan")
