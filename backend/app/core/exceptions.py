from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppError(Exception):
    def __init__(self, message: str, code: int = 40001, status_code: int = 400):
        self.message = message
        self.code = code
        self.status_code = status_code


def success(data=None, message: str = "success") -> dict:
    return {"code": 0, "message": message, "data": {} if data is None else data}


def error_response(message: str, code: int, status_code: int) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"code": code, "message": message, "data": None})


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        return error_response(exc.message, exc.code, exc.status_code)

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        code = 40003 if exc.status_code == 403 else 40004 if exc.status_code == 404 else 40001
        return error_response(str(exc.detail), code, exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
        return error_response(str(exc.errors()[0]["msg"]), 40002, 422)

