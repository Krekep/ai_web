from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, File, Form, UploadFile, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database.database import get_db
from app.ml_model.ml_model import ImageClassifier
from app.models.models import APIKey, ImagePrediction, DEFAULT_SESSION_TITLE
from app.routers.router import (
    get_current_api_key,
    ensure_session_access,
    get_model,
    get_session_or_404,
)
from app.schemas.schemas import ImagePredictResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/predict", tags=["predict"])
settings = get_settings()

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


@router.post("/", response_model=ImagePredictResponse, status_code=status.HTTP_200_OK)
async def predict_image(
    session_id: int = Form(..., ge=1),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    api_key: APIKey = Depends(get_current_api_key),
    model: ImageClassifier = Depends(get_model),
) -> ImagePredictResponse:
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type '{file.content_type}'. Allowed: jpeg, png, webp, gif.",
        )

    image_bytes = await file.read()
    if len(image_bytes) > settings.MAX_IMAGE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Image too large. Max size: {settings.MAX_IMAGE_SIZE_BYTES // (1024 * 1024)} MB.",
        )

    prediction_session = await get_session_or_404(session_id, db)
    ensure_session_access(prediction_session, api_key.owner_id)

    logger.info(
        "predict(): file='%s' size=%d bytes session=%d",
        file.filename,
        len(image_bytes),
        session_id,
    )

    top_k = await model.predict(image_bytes)
    top_result = top_k[0]

    filename = file.filename or "upload"
    if prediction_session.title == DEFAULT_SESSION_TITLE:
        prediction_session.title = filename[:120]

    entry = ImagePrediction(
        user_id=api_key.owner_id,
        api_key_id=api_key.id,
        session_id=session_id,
        filename=filename,
        top_label=top_result["label"],
        top_score=top_result["score"],
        top_k=top_k,
        model_name=model.model_name,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)

    logger.info(
        "predict(): done — label='%s' score=%.4f id=%d",
        entry.top_label,
        entry.top_score,
        entry.id,
    )

    return ImagePredictResponse(
        id=entry.id,
        user_id=api_key.owner_id,
        session_id=entry.session_id,
        filename=entry.filename,
        top_label=entry.top_label,
        top_score=entry.top_score,
        top_k=entry.top_k,
        model_name=entry.model_name,
        created_at=entry.created_at,
    )
