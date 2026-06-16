from datetime import datetime
from enum import Enum
from typing import List

from pydantic import BaseModel, ConfigDict, field_validator, model_validator


class StatusEncomenda(str, Enum):
    RASCUNHO = "rascunho"
    CONFIRMADA = "confirmada"
    EM_PREPARO = "em_preparo"
    ENTREGUE = "entregue"
    CANCELADA = "cancelada"


class ItemEncomendaCreate(BaseModel):
    produto_id: int
    quantidade: int

    @field_validator("quantidade")
    @classmethod
    def validar_quantidade(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("Quantidade deve ser maior que zero")
        return value


class EncomendaCreate(BaseModel):
    cliente_id: int
    itens: List[ItemEncomendaCreate]

    @model_validator(mode="after")
    def validar_itens(self) -> "EncomendaCreate":
        if not self.itens:
            raise ValueError("Encomenda deve possuir pelo menos um item")

        produtos = [item.produto_id for item in self.itens]
        if len(produtos) != len(set(produtos)):
            raise ValueError("Nao informe o mesmo produto mais de uma vez")

        return self


class ItemEncomendaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    produto_id: int
    quantidade: int
    preco_unitario: float
    subtotal: float


class EncomendaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cliente_id: int
    data_criacao: datetime
    status: StatusEncomenda
    total: float
    itens: List[ItemEncomendaResponse]
