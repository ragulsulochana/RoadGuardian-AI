import secrets
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
from pydantic import BaseModel, Field


class DispatchAgentInput(BaseModel):
    ticket_id: str = "WO-849201"
    hazard_type: str = "Deep Pothole"
    location_address: str = "Mount Road Signal, Ward 4"
    latitude: float = 13.0827
    longitude: float = 80.2707
    priority_score: float = Field(default=88.0, ge=0.0, le=100.0)
    severity: str = "HIGH"


class RecommendedDispatchAssignment(BaseModel):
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
    notification_payloads: List[Dict[str, str]]


class DispatchAIAgent:
    """
    Agentic Crew & Logistics Dispatch Optimizer for Municipal Operations.
    Optimizes team, vehicle, route, and schedule assignment for field operations.
    """

    CREWS = [
        {"id": "CREW-Z4-A", "name": "Zone 4 Emergency Asphalt Crew A", "vehicle": "TRUCK-Z4-01 (Asphalt Patching Truck)", "engineer_id": "ENG-401", "engineer_name": "Er. Rajesh Kumar"},
        {"id": "CREW-Z2-B", "name": "Zone 2 Concrete Patch Team B", "vehicle": "TRUCK-Z2-04 (Concrete Mixer Van)", "engineer_id": "ENG-208", "engineer_name": "Er. Priya Sundaram"},
        {"id": "CREW-Z5-C", "name": "Zone 5 Utility Repair Squad", "vehicle": "TRUCK-Z5-02 (Heavy Compactor Rig)", "engineer_id": "ENG-512", "engineer_name": "Er. Vikramaditya"},
    ]

    def optimize_dispatch(self, input_data: DispatchAgentInput) -> RecommendedDispatchAssignment:
        dispatch_id = f"DSP-{secrets.token_hex(3).upper()}"

        # Match crew based on hazard type or location
        crew_idx = 0
        if "concrete" in input_data.hazard_type.lower() or "manhole" in input_data.hazard_type.lower():
            crew_idx = 1
        elif "sign" in input_data.hazard_type.lower() or "zebra" in input_data.hazard_type.lower():
            crew_idx = 2

        selected_crew = self.CREWS[crew_idx]

        # Schedule calculation
        now = datetime.now(timezone.utc)
        transit_mins = 25
        start_time = now + timedelta(minutes=15)
        completion_time = start_time + timedelta(hours=2, minutes=30)
        sla_deadline = now + timedelta(hours=12 if input_data.priority_score >= 80 else 24)

        dispatch_notes = (
            f"Optimized dispatch assigned {selected_crew['name']} with vehicle {selected_crew['vehicle']}. "
            f"Estimated transit time: {transit_mins} mins. Scheduled completion before {completion_time.strftime('%H:%M UTC')}."
        )

        notifications = [
            {
                "recipient_role": "Engineer",
                "recipient_name": selected_crew["engineer_name"],
                "channel": "PUSH_NOTIFICATION",
                "title": f"New Work Order Assignment: {input_data.ticket_id}",
                "body": f"Proceed to {input_data.location_address}. Vehicle assigned: {selected_crew['vehicle']}.",
            },
            {
                "recipient_role": "Supervisor",
                "recipient_name": "Control Center Supervisor",
                "channel": "SYSTEM_ALERT",
                "title": f"Crew Dispatched: {selected_crew['name']}",
                "body": f"Dispatched for high-priority hazard {input_data.ticket_id}. SLA Deadline: {sla_deadline.strftime('%Y-%m-%d %H:%M UTC')}.",
            },
            {
                "recipient_role": "Citizen",
                "recipient_name": "Citizen Reporter",
                "channel": "SMS",
                "title": "RoadGuardian Update",
                "body": f"Your road hazard report {input_data.ticket_id} has been dispatched. Crew is en route to site.",
            },
        ]

        return RecommendedDispatchAssignment(
            dispatch_id=dispatch_id,
            ticket_id=input_data.ticket_id,
            assigned_engineer_name=selected_crew["engineer_name"],
            assigned_engineer_id=selected_crew["engineer_id"],
            assigned_vehicle_code=selected_crew["vehicle"],
            assigned_repair_team=selected_crew["name"],
            scheduled_dispatch_start=start_time,
            scheduled_repair_completion=completion_time,
            sla_deadline=sla_deadline,
            route_travel_time_minutes=transit_mins,
            dispatch_notes=dispatch_notes,
            notification_payloads=notifications,
        )

    def rank_priority_queue(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        # Sort queue by priority score descending
        return sorted(tickets, key=lambda t: t.get("priority_score", 0.0), reverse=True)
