from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.produto_schema import ProdutoCreate, ProdutoResponse
from app.services import produto_service


router = APIRouter(prefix="/produtos", tags=["produtos"])


@router.post("/", response_model=ProdutoResponse)
def criar_produto(produto: ProdutoCreate, db: Session = Depends(get_db)) -> ProdutoResponse:
    return produto_service.criar_produto(db, produto)


@router.get("/", response_model=List[ProdutoResponse])
def listar_produtos(
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
    nome: str | None = None,
    estoque_min: int | None = Query(None, ge=0),
    db: Session = Depends(get_db)
) -> List[ProdutoResponse]:
    return produto_service.listar_produtos(
        db,
        limit=limit,
        offset=offset,
        nome=nome,
        estoque_min=estoque_min
    )


@router.get("/{produto_id}", response_model=ProdutoResponse)
def buscar_produto(produto_id: int, db: Session = Depends(get_db)) -> ProdutoResponse:
    return produto_service.buscar_produto_obrigatorio(db, produto_id)
