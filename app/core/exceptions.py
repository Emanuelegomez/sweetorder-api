from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class BusinessError(Exception):
    def __init__(
        self,
        status_code: int,
        error: str,
        message: str,
        details: dict | None = None
    ) -> None:
        self.status_code = status_code
        self.error = error
        self.message = message
        self.details = details or {}


async def business_exception_handler(
    request: Request,
    exc: BusinessError
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error,
            "message": exc.message,
            "details": exc.details
        }
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": "VALIDATION_ERROR",
            "message": "Erro de validacao",
            "details": jsonable_encoder(exc.errors())
        }
    )
