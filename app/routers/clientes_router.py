from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.cliente_schema import ClienteCreate, ClienteResponse
from app.services import cliente_service


router = APIRouter(prefix="/clientes", tags=["clientes"])


@router.post("/", response_model=ClienteResponse)
def criar_cliente(cliente: ClienteCreate, db: Session = Depends(get_db)) -> ClienteResponse:
    return cliente_service.criar_cliente(db, cliente)


@router.get("/", response_model=list[ClienteResponse])
def listar_clientes(
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
) -> list[ClienteResponse]:
    return cliente_service.listar_clientes(db, limit=limit, offset=offset)
