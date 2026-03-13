from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AuthError(Exception):
    def __init__(self, message: str = "认证失败"):
        self.message = message


class NotFoundError(Exception):
    def __init__(self, message: str = "资源不存在"):
        self.message = message


class ForbiddenError(Exception):
    def __init__(self, message: str = "无权访问"):
        self.message = message


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AuthError)
    async def auth_error_handler(_request: Request, exc: AuthError):
        return JSONResponse(status_code=401, content={"code": 401, "message": exc.message})

    @app.exception_handler(NotFoundError)
    async def not_found_handler(_request: Request, exc: NotFoundError):
        return JSONResponse(status_code=404, content={"code": 404, "message": exc.message})

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(_request: Request, exc: ForbiddenError):
        return JSONResponse(status_code=403, content={"code": 403, "message": exc.message})
