from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field

from backend.database.enums import MediaStatus, MediaType


class UploadSessionCreate(BaseModel):
    file_name: str
    file_size_bytes: int = Field(gt=0)
    mime_type: str
    media_type: MediaType = MediaType.IMAGE


class UploadSessionResponse(BaseModel):
    upload_url: str
    object_key: str
    media_id: UUID
    expires_in_seconds: int = 3600


class MediaAssetResponse(BaseModel):
    id: UUID
    organization_id: UUID
    object_key: str
    media_type: MediaType
    status: MediaStatus
    mime_type: str
    file_size_bytes: int
    public_url: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    captured_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True
