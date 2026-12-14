import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute

from src.auth.router import router as auth_router
from src.core.config import settings
from src.core.database import Session
from src.core.exceptions import AppError, ErrorCode
from src.core.init_db import create_tables, init_db
from src.core.logging import configure_logging
from src.reports.router import router as reports_router
from src.users.router import router as users_router

configure_logging(level=settings.log_level_int)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    logger.info("Starting %s in %s mode", settings.app_name, settings.environment)
    logger.info("Log level: %s", settings.log_level)
    logger.info(
        "Access token expiration: %s minutes", settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    await create_tables()
    async with Session() as session:
        await init_db(db=session)
    yield


def custom_generate_unique_id(route: APIRoute) -> str:
    if route.tags:
        return f"{route.tags[0]}-{route.name}"
    return route.name


IS_PROD = settings.environment == "prod"

app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
    version="0.1.0",
    swagger_ui_parameters={"defaultModelsExpandDepth": -1},
    generate_unique_id_function=custom_generate_unique_id,
    docs_url=None if IS_PROD else "/docs",
    redoc_url=None if IS_PROD else "/redoc",
    openapi_url=None if IS_PROD else "/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    content: dict[str, Any] = {
        "code": exc.code,
        "detail": exc.detail,
    }
    if exc.field is not None:
        content["field"] = exc.field
    if exc.params is not None:
        content["params"] = exc.params
    return JSONResponse(
        status_code=exc.status_code,
        content=content,
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    _: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = exc.errors()
    for err in errors:
        if err.get("type") == "missing":
            loc = err.get("loc", ())
            field = str(loc[-1]) if loc else None
            content: dict[str, Any] = {
                "code": ErrorCode.REQUIRED_FIELD,
                "detail": "This field is required",
            }
            if field is not None:
                content["field"] = field
            return JSONResponse(status_code=422, content=content)
    return JSONResponse(
        status_code=422,
        content={
            "code": ErrorCode.VALIDATION_ERROR,
            "detail": "Invalid request payload",
            "errors": errors,
        },
    )


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Liveness check endpoint."""
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(users_router)
app.include_router(reports_router)
