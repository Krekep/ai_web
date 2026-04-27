from __future__ import annotations

import logging
from typing import Optional
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Security,
    status,
)
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import desc, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import app.main as main_app
from app.config import get_settings
from app.database.database import get_db
from app.ml_model.ml_model import ImageClassifier
from app.models.models import (
    APIKey,
    DEFAULT_SESSION_TITLE,
    User,
    PredictionSession,
)
from app.schemas.schemas import HealthResponse

logger = logging.getLogger(__name__)

router = APIRouter()
settings = get_settings()
api_key_header = APIKeyHeader(name=settings.API_KEY_HEADER_NAME, auto_error=False)
bearer_security = HTTPBearer(auto_error=False)


def get_model() -> ImageClassifier:
    return main_app.ml_model_state["ml_model"]


async def get_current_api_key(
    db: AsyncSession = Depends(get_db),
    header_api_key: Optional[str] = Security(api_key_header),
    bearer_credentials: Optional[HTTPAuthorizationCredentials] = Security(
        bearer_security
    ),
) -> APIKey:
    token = header_api_key
    if token is None and bearer_credentials is not None:
        token = bearer_credentials.credentials

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Provide `{settings.API_KEY_HEADER_NAME}` header or Bearer token.",
        )

    stmt = (
        select(APIKey).options(selectinload(APIKey.owner)).where(APIKey.token == token)
    )
    api_key = (await db.execute(stmt)).scalar_one_or_none()
    if api_key is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not valid auth key.",
        )

    return api_key


async def get_user_or_404(
    user_id: UUID,
    db: AsyncSession,
    *,
    with_api_keys: bool = False,
) -> User:
    stmt = select(User).where(User.id == user_id)
    if with_api_keys:
        stmt = stmt.options(selectinload(User.api_keys))

    user = (await db.execute(stmt)).scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User was not found.",
        )
    return user


async def get_session_or_404(
    session_id: int,
    db: AsyncSession,
    *,
    with_history: bool = False,
) -> PredictionSession:
    stmt = select(PredictionSession).where(PredictionSession.id == session_id)
    if with_history:
        stmt = stmt.options(selectinload(PredictionSession.predictions))

    chat_session = (await db.execute(stmt)).scalar_one_or_none()
    if chat_session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session was not found.",
        )
    return chat_session


def ensure_user_access(user_id: UUID, api_key: APIKey) -> None:
    if api_key.owner_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API key does not belong to requested user.",
        )


def ensure_session_access(session: PredictionSession, user_id: UUID) -> None:
    if session.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Prediction session does not belong to requested user.",
        )


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health(db: AsyncSession = Depends(get_db)) -> HealthResponse:
    await db.execute(text("SELECT 1"))
    return HealthResponse(
        status="ok",
        model_loaded="ml_model" in main_app.ml_model_state,
        database="ok",
    )
