from pydantic import BaseModel, ConfigDict, EmailStr, field_validator


class ClienteCreate(BaseModel):
    nome: str
    telefone: str
    email: EmailStr

    @field_validator("nome", "telefone")
    @classmethod
    def validar_texto_obrigatorio(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Campo obrigatorio")
        return value.strip()


class ClienteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    telefone: str
    email: str
