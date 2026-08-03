from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field

from backend.database.enums import HazardSeverity, HazardStatus


class HazardCategoryResponse(BaseModel):
    id: UUID
    name: str
    code: str
    description: str | None = None
    default_severity: HazardSeverity
    sla_hours: int

    class Config:
        from_attributes = True


class HazardDetectionCreate(BaseModel):
    media_asset_id: UUID
    category_id: UUID
    confidence: float = Field(ge=0.0, le=1.0)
    severity: HazardSeverity
    latitude: float | None = None
    longitude: float | None = None
    bounding_box: dict = Field(default_factory=dict)
    metadata_json: dict = Field(default_factory=dict)


class HazardDetectionResponse(BaseModel):
    id: UUID
    organization_id: UUID
    media_asset_id: UUID
    category_id: UUID
    confidence: float
    severity: HazardSeverity
    latitude: float | None = None
    longitude: float | None = None
    bounding_box: dict
    created_at: datetime

    class Config:
        from_attributes = True


class HazardCaseResponse(BaseModel):
    id: UUID
    canonical_code: str
    organization_id: UUID
    category_id: UUID
    ward_id: UUID | None = None
    status: HazardStatus
    severity: HazardSeverity
    latitude: float
    longitude: float
    address_text: str | None = None
    detection_count: int
    complaint_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MergeHazardCasesRequest(BaseModel):
    target_case_id: UUID
    source_case_ids: list[UUID]
    merge_reason: str | None = None
