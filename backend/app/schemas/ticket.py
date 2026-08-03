from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field

from backend.database.enums import PriorityLevel, TicketStatus, AssignmentStatus, VerificationStatus


class RepairTicketCreate(BaseModel):
    hazard_case_id: UUID
    department_id: UUID | None = None
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None
    priority: PriorityLevel = PriorityLevel.MEDIUM
    estimated_cost: float | None = None
    due_date: datetime | None = None


class AutoGenerateTicketRequest(BaseModel):
    hazard_case_id: str = "HZ-90412"
    hazard_type: str = "Deep Pothole"
    hazard_size_sq_m: float = Field(default=2.5, ge=0.1)
    location_address: str = "Mount Road Signal, Ward 4, Chennai"
    severity: str = "HIGH"
    priority_score: float = Field(default=85.0, ge=0.0, le=100.0)


class AutoGenerateTicketResponse(BaseModel):
    ticket_number: str
    title: str
    description: str
    department: str
    priority: str
    priority_score: float
    estimated_cost: float
    required_materials: list[str]
    repair_instructions: list[str]
    engineer_notes: str
    deadline: datetime
    formatted_due_date: str
    currency: str = "INR"


class TicketAssignRequest(BaseModel):
    engineer_user_id: UUID
    notes: str | None = None


class TicketStatusPatch(BaseModel):
    status: TicketStatus
    note: str | None = None


class ClosureEvidenceCreate(BaseModel):
    media_asset_ids: list[UUID] = Field(min_length=1)
    notes: str | None = None
    materials_used: str | None = None
    residual_hazard_score: float = Field(default=0.0, ge=0.0, le=1.0)


class RepairTicketResponse(BaseModel):
    id: UUID
    ticket_number: str
    organization_id: UUID
    department_id: UUID | None = None
    hazard_case_id: UUID
    title: str
    description: str | None = None
    status: TicketStatus
    priority: PriorityLevel
    estimated_cost: float | None = None
    assigned_engineer_id: UUID | None = None
    assigned_at: datetime | None = None
    due_date: datetime | None = None
    closed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TicketAssignmentResponse(BaseModel):
    id: UUID
    ticket_id: UUID
    engineer_user_id: UUID
    assigned_by_user_id: UUID | None = None
    status: AssignmentStatus
    notes: str | None = None
    assigned_at: datetime

    class Config:
        from_attributes = True
