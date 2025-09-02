from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette import status

from app.core.logging_config import configure_logging
from app.api.routes.auth import router as auth_router
from app.api.routes.tasks import router as tasks_router
from app.api.routes.health import router as health_router

from app.core.errors import http_exception_handler, validation_exception_handler

configure_logging()

app = FastAPI(
    title="TODO API",
    version="1.0.0",
    description="API REST para administrar TODOs con FastAPI y PostgreSQL.",
)

# CORS (ajusta orígenes según sea necesario)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas
app.include_router(health_router, prefix="/health", tags=["health"])
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(tasks_router, prefix="/tasks", tags=["tasks"])

# Manejadores de errores
app.add_exception_handler(RequestValidationError, validation_exception_handler)
from fastapi import HTTPException
app.add_exception_handler(HTTPException, http_exception_handler)
