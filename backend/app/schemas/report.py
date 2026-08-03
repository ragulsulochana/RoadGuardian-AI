from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr

from backend.database.enums import ComplaintStatus, ReportSource
from backend.app.schemas.media import MediaAssetResponse


class ComplaintCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=5)
    source: ReportSource = ReportSource.CITIZEN_WEB
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    address_text: str | None = None
    ward_id: UUID | None = None
    contact_email: EmailStr | None = None
    contact_phone: str | None = None
    media_ids: list[UUID] = Field(default_factory=list)


class ComplaintUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, min_length=5)
    address_text: str | None = None
    latitude: float | None = Field(default=None, ge=-90.0, le=90.0)
    longitude: float | None = Field(default=None, ge=-180.0, le=180.0)
    ward_id: UUID | None = None
    media_ids: list[UUID] | None = None


class ComplaintStatusUpdate(BaseModel):
    status: ComplaintStatus
    note: str | None = None


class ComplaintResponse(BaseModel):
    id: UUID
    tracking_code: str
    organization_id: UUID
    title: str
    description: str
    source: ReportSource
    status: ComplaintStatus
    latitude: float | None = None
    longitude: float | None = None
    address_text: str | None = None
    ward_id: UUID | None = None
    submitted_by_user_id: UUID | None = None
    created_at: datetime
    updated_at: datetime
    media_assets: list[MediaAssetResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True


class ComplaintTimelineItem(BaseModel):
    status: str
    label: str
    timestamp: datetime | None = None
    is_completed: bool
    notes: str | None = None


class ComplaintStatusTrackingResponse(BaseModel):
    tracking_code: str
    complaint_id: UUID
    title: str
    current_status: ComplaintStatus
    submitted_at: datetime
    assigned_work_order: str | None = None
    timeline: list[ComplaintTimelineItem]
