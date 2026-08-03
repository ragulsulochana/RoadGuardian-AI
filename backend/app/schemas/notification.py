from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field

from backend.database.enums import NotificationChannel, NotificationStatus


class NotificationCreate(BaseModel):
    recipient_user_id: UUID | None = None
    recipient_email: str | None = None
    recipient_phone: str | None = None
    channel: NotificationChannel = NotificationChannel.EMAIL
    title: str
    body: str
    metadata_json: dict = Field(default_factory=dict)


class OmnichannelDispatchRequest(BaseModel):
    recipient_type: str = "CITIZEN"
    recipient_contact: str = "citizen@example.com"
    event_type: str = "COMPLAINT_UPDATE"
    tracking_code: str = "RG-CHEN-849201"
    hazard_title: str = "Deep Pothole near Bus Stop"
    current_status: str = "IN_PROGRESS"
    assigned_crew: str | None = "Zone 4 Asphalt Repair Crew"
    language_code: str = "en"


class ChannelDeliveryDTO(BaseModel):
    channel: str
    recipient: str
    subject_or_title: str
    body_text: str
    status: str
    provider: str
    sent_at: datetime


class OmnichannelDispatchResponse(BaseModel):
    notification_id: str
    tracking_code: str
    event_type: str
    dispatched_channels: list[ChannelDeliveryDTO]


class NotificationResponse(BaseModel):
    id: UUID
    organization_id: UUID
    recipient_user_id: UUID | None = None
    channel: NotificationChannel
    status: NotificationStatus
    title: str
    body: str
    created_at: datetime

    class Config:
        from_attributes = True
