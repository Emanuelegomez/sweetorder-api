from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

import app.models.cliente
import app.models.encomenda
import app.models.item_encomenda
import app.models.produto
from app.core.database import Base, engine
from app.core.exceptions import BusinessError, business_exception_handler, validation_exception_handler
from app.routers.clientes_router import router as clientes_router
from app.routers.encomendas_router import router as encomendas_router
from app.routers.produtos_router import router as produtos_router


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Gestao de Encomendas de Doces",
    version="1.0.0"
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)
app.add_exception_handler(
    BusinessError,
    business_exception_handler
)

app.include_router(clientes_router)
app.include_router(produtos_router)
app.include_router(encomendas_router)


@app.get("/")
def home() -> dict[str, str]:
    return {
        "message": "API de Encomendas de Doces funcionando"
    }
