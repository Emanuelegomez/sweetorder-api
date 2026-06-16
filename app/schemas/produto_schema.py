from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator


class ProdutoBase(BaseModel):
    nome: str
    descricao: Optional[str] = None
    preco: float
    estoque: int


class ProdutoCreate(ProdutoBase):
    @field_validator("nome")
    @classmethod
    def validar_nome(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Nome do produto e obrigatorio")
        return value.strip()

    @field_validator("preco")
    @classmethod
    def validar_preco(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("Preco deve ser maior que zero")
        return value

    @field_validator("estoque")
    @classmethod
    def validar_estoque(cls, value: int) -> int:
        if value < 0:
            raise ValueError("Estoque nao pode ser negativo")
        return value


class ProdutoResponse(ProdutoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
