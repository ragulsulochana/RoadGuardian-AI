from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Dict, Any


class DispatchRecommendationRequest(BaseModel):
    ticket_id: str = "WO-849201"
    hazard_type: str = "Deep Pothole"
    location_address: str = "Mount Road Signal, Ward 4"
    latitude: float = 13.0827
    longitude: float = 80.2707
    priority_score: float = Field(default=88.0, ge=0.0, le=100.0)
    severity: str = "HIGH"


class DispatchNotificationItem(BaseModel):
    recipient_role: str
    recipient_name: str
    channel: str
    title: str
    body: str


class DispatchRecommendationResponse(BaseModel):
    dispatch_id: str
    ticket_id: str
    assigned_engineer_name: str
    assigned_engineer_id: str
    assigned_vehicle_code: str
    assigned_repair_team: str
    scheduled_dispatch_start: datetime
    scheduled_repair_completion: datetime
    sla_deadline: datetime
    route_travel_time_minutes: int
    dispatch_notes: str
    notification_payloads: List[DispatchNotificationItem]
