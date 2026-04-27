from __future__ import annotations

import logging
import secrets
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import desc, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.database import get_db
from app.models.models import APIKey, ImagePrediction, PredictionSession, User
from app.routers.router import (
    get_user_or_404,
    get_current_api_key,
    ensure_user_access,
    get_session_or_404,
    ensure_session_access,
)
from app.schemas.schemas import (
    APIKeyCreatedResponse,
    APIKeyCreateRequest,
    APIKeyResponse,
    ImagePredictionHistoryResponse,
    PredictionSessionCreateRequest,
    PredictionSessionResponse,
    UserCreateRequest,
    UserResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    request: UserCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> User:
    user = User(username=request.username, email=request.email)
    db.add(user)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        logger.warning("User creation failed because of unique constraint: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this username or email already exists.",
        ) from exc

    await db.refresh(user)
    return user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> User:
    return await get_user_or_404(user_id, db)


@router.post(
    "/{user_id}/api-keys",
    response_model=APIKeyCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["api-keys"],
)
async def create_api_key(
    user_id: UUID,
    request: APIKeyCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> APIKey:
    user = await get_user_or_404(user_id, db)
    api_key = APIKey(
        name=request.name,
        token=secrets.token_urlsafe(32),
        owner_id=user.id,
    )
    db.add(api_key)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        logger.warning("API key creation failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not create API key. Please retry.",
        ) from exc

    await db.refresh(api_key)
    return api_key


@router.get(
    "/{user_id}/api-keys",
    response_model=list[APIKeyResponse],
    tags=["api-keys"],
)
async def list_api_keys(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> list[APIKey]:
    await get_user_or_404(user_id, db)
    stmt = (
        select(APIKey)
        .where(APIKey.owner_id == user_id)
        .order_by(desc(APIKey.created_at))
    )
    return list((await db.execute(stmt)).scalars().all())


@router.post(
    "/{user_id}/sessions",
    response_model=PredictionSessionResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["chat-sessions"],
)
async def create_session(
    user_id: UUID,
    request: PredictionSessionCreateRequest,
    db: AsyncSession = Depends(get_db),
    api_key: APIKey = Depends(get_current_api_key),
) -> PredictionSession:
    await get_user_or_404(user_id, db)
    ensure_user_access(user_id, api_key)

    chat_session = PredictionSession(user_id=user_id, title=request.title)
    db.add(chat_session)
    await db.commit()
    await db.refresh(chat_session)
    return chat_session


@router.get(
    "/{user_id}/sessions",
    response_model=list[PredictionSessionResponse],
    tags=["chat-sessions"],
)
async def list_chat_sessions(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    api_key: APIKey = Depends(get_current_api_key),
) -> list[PredictionSession]:
    ensure_user_access(user_id, api_key)
    stmt = (
        select(PredictionSession)
        .where(PredictionSession.user_id == user_id)
        .order_by(desc(PredictionSession.created_at))
    )
    return list((await db.execute(stmt)).scalars().all())


@router.get(
    "/{user_id}/sessions/{session_id}",
    response_model=list[ImagePredictionHistoryResponse],
    tags=["chat-sessions"],
)
async def get_chat_session_history(
    user_id: UUID,
    session_id: int,
    db: AsyncSession = Depends(get_db),
    api_key: APIKey = Depends(get_current_api_key),
) -> list[ImagePrediction]:
    ensure_user_access(user_id, api_key)
    session = await get_session_or_404(session_id, db, with_history=True)
    ensure_session_access(session, user_id)
    return list(session.predictions)


@router.get(
    "/{user_id}/predictions",
    response_model=list[ImagePredictionHistoryResponse],
    tags=["predictions"],
)
async def list_predictions(
    user_id: UUID,
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    api_key: APIKey = Depends(get_current_api_key),
) -> list[ImagePrediction]:
    ensure_user_access(user_id, api_key)
    stmt = (
        select(ImagePrediction)
        .where(ImagePrediction.user_id == user_id)
        .order_by(desc(ImagePrediction.created_at))
        .limit(limit)
    )
    return list((await db.execute(stmt)).scalars().all())
