from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.encomenda_schema import EncomendaCreate, EncomendaResponse, StatusEncomenda
from app.services import encomenda_service


router = APIRouter(prefix="/encomendas", tags=["encomendas"])


@router.post("/", response_model=EncomendaResponse)
def criar_encomenda(encomenda: EncomendaCreate, db: Session = Depends(get_db)) -> EncomendaResponse:
    return encomenda_service.criar_encomenda(db, encomenda)


@router.get("/", response_model=List[EncomendaResponse])
def listar_encomendas(
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: StatusEncomenda | None = None,
    db: Session = Depends(get_db)
) -> List[EncomendaResponse]:
    return encomenda_service.listar_encomendas(db, limit=limit, offset=offset, status=status)


@router.patch("/{encomenda_id}/status", response_model=EncomendaResponse)
def atualizar_status(
    encomenda_id: int,
    status: StatusEncomenda,
    db: Session = Depends(get_db)
) -> EncomendaResponse:
    return encomenda_service.atualizar_status(db, encomenda_id, status)
