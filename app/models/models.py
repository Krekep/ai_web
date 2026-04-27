from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base

DEFAULT_SESSION_TITLE = "New session"


class User(Base):
    __tablename__ = "user"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(), primary_key=True, default=uuid.uuid4, comment="Primary key."
    )

    username: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, comment="User`s name."
    )

    email: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, comment="User`s email."
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        comment="Account creation date.",
    )

    api_keys: Mapped[list["APIKey"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    prediction_sessions: Mapped[list["PredictionSession"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )
    predictions: Mapped[list["ImagePrediction"]] = relationship(
        back_populates="user", lazy="selectin"
    )


class PredictionSession(Base):
    __tablename__ = "prediction_session"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, comment="Primary key."
    )
    title: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        default=DEFAULT_SESSION_TITLE,
        comment="Human-readable session title.",
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(), ForeignKey("user.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        index=True,
        comment="Session creation date.",
    )

    user: Mapped[Optional["User"]] = relationship(back_populates="prediction_sessions")
    predictions: Mapped[list["ImagePrediction"]] = relationship(
        back_populates="prediction_session",
        lazy="selectin",
        order_by="ImagePrediction.created_at",
    )


class ImagePrediction(Base):
    __tablename__ = "image_prediction"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, comment="Primary key."
    )
    filename: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="Original uploaded filename."
    )
    top_label: Mapped[str] = mapped_column(
        Text, nullable=False, comment="Top-1 predicted class label."
    )
    top_score: Mapped[float] = mapped_column(
        Float, nullable=False, comment="Top-1 confidence score."
    )
    top_k: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        comment="Full top-K results [{label, score}, ...].",
    )
    model_name: Mapped[str] = mapped_column(
        String(128), nullable=False, comment="HuggingFace model used."
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(), ForeignKey("user.id", ondelete="SET NULL"), nullable=True, index=True
    )
    api_key_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("api_key.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("prediction_session.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        index=True,
        comment="Prediction creation date.",
    )

    user: Mapped[Optional["User"]] = relationship(back_populates="predictions")
    api_key: Mapped[Optional["APIKey"]] = relationship(back_populates="predictions")
    prediction_session: Mapped["PredictionSession"] = relationship(
        back_populates="predictions"
    )


class APIKey(Base):
    __tablename__ = "api_key"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, comment="Primary key."
    )

    name: Mapped[str] = mapped_column(Text, nullable=False, comment="Key name.")

    token: Mapped[str] = mapped_column(
        String(128),
        unique=True,
        nullable=False,
        index=True,
        comment="Opaque API key token.",
    )

    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(), ForeignKey("user.id", ondelete="CASCADE")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        comment="Account creation date.",
    )

    owner: Mapped["User"] = relationship(back_populates="api_keys")

    predictions: Mapped[list["ImagePrediction"]] = relationship(
        back_populates="api_key", lazy="selectin"
    )
