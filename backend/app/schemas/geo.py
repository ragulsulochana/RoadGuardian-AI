from uuid import UUID
from pydantic import BaseModel, Field


class WardResponse(BaseModel):
    id: UUID
    organization_id: UUID
    name: str
    code: str
    ward_number: int | None = None

    class Config:
        from_attributes = True


class LocationQuery(BaseModel):
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    radius_meters: float = Field(default=500.0, gt=0.0, le=50000.0)


class HazardHotspotResponse(BaseModel):
    id: UUID
    ward_id: UUID | None = None
    category_id: UUID | None = None
    latitude: float
    longitude: float
    hazard_count: int
    severity_score: float
    radius_meters: float

    class Config:
        from_attributes = True
