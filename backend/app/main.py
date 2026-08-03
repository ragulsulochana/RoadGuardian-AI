import sys
import os

# Bootstrap python path to resolve 'backend' module from workspace root
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.v1.router import api_router
from backend.app.core.config import settings
from backend.app.core.db import AsyncSessionFactory
from backend.app.core.exceptions import register_exception_handlers
from backend.app.core.logging import configure_logging, log
from backend.app.core.middleware import RequestContextMiddleware
from backend.app.core.redis import close_redis_pool, initialize_redis
from backend.app.services.bootstrap_service import BootstrapService


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging(settings.log_level)
    await initialize_redis(settings.redis_url)
    async with AsyncSessionFactory() as session:
        await BootstrapService(session).ensure_core_records()
    log.info("application_startup", environment=settings.environment)
    yield
    await close_redis_pool()
    log.info("application_shutdown", environment=settings.environment)


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url,
    openapi_url=settings.openapi_url,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestContextMiddleware)

register_exception_handlers(app)
app.include_router(api_router, prefix=settings.api_v1_prefix)
