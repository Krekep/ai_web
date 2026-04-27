from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    computed_field,
    field_validator,
    model_validator,
)


class APIResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserCreateRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=50)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Username should not be empty.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if "@" not in cleaned or "." not in cleaned.split("@")[-1]:
            raise ValueError("Email should look like a valid address.")
        return cleaned


class UserResponse(APIResponseModel):
    id: uuid.UUID
    username: str
    email: str
    created_at: datetime


class APIKeyCreateRequest(BaseModel):
    name: str = Field(min_length=3, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("API key name should not be empty.")
        return cleaned


class APIKeyResponse(APIResponseModel):
    id: int
    name: str
    owner_id: uuid.UUID
    created_at: datetime


class APIKeyCreatedResponse(APIKeyResponse):
    token: str


class PredictionSessionCreateRequest(BaseModel):
    title: str = Field(default="New session", min_length=1, max_length=120)

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Session title should not be empty.")
        return v


class PredictionSessionResponse(APIResponseModel):
    id: int
    title: str
    user_id: Optional[uuid.UUID]
    created_at: datetime


class ImagePredictResponse(BaseModel):
    id: int
    user_id: uuid.UUID
    session_id: int
    filename: str
    top_label: str
    top_score: float
    top_k: list[dict]
    model_name: str
    created_at: datetime


class ImagePredictionHistoryResponse(APIResponseModel):
    id: int
    filename: str
    top_label: str
    top_score: float
    top_k: list[dict]
    model_name: str
    user_id: Optional[uuid.UUID]
    api_key_id: Optional[int]
    session_id: int
    created_at: datetime


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model_loaded: bool
    database: Literal["ok"]
