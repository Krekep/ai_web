import json
import logging
import time
from contextlib import asynccontextmanager
from logging.config import dictConfig
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import get_settings
from app.database.database import engine
from app.ml_model.ml_model import ImageClassifier
from app.routers import users
from app.routers import predict
from app.routers.router import router

settings = get_settings()

with (Path(__file__).resolve().parent.parent / "log_config.json").open(
    encoding="utf-8"
) as log_config_file:
    dictConfig(json.load(log_config_file))

logger = logging.getLogger(__name__)

ml_model_state: dict[str, Any] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    started_at = time.perf_counter()
    async with engine.begin() as connection:
        await connection.execute(text("SELECT 1"))
    ml_model_state["ml_model"] = ImageClassifier(
        model_name=settings.HF_MODEL_NAME,
        top_k=settings.HF_TOP_K,
    )
    logger.info(
        "Server is ready to accept connections in %.1fms.",
        (time.perf_counter() - started_at) * 1000,
    )
    yield
    ml_model_state.clear()
    await engine.dispose()
    logger.info("Application shutdown completed.")


app = FastAPI(title=settings.APP_TITLE, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
app.include_router(predict.router)
app.include_router(users.router)
