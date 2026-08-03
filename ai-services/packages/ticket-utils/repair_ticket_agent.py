import secrets
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
from pydantic import BaseModel, Field


class AutoGenerateTicketInput(BaseModel):
    hazard_case_id: str = "HZ-90412"
    hazard_type: str = "Deep Pothole"
    hazard_size_sq_m: float = Field(default=2.5, ge=0.1)
    location_address: str = "Mount Road Signal, Ward 4, Chennai"
    severity: str = "HIGH"
    priority_score: float = Field(default=85.0, ge=0.0, le=100.0)


class GeneratedRepairTicketResult(BaseModel):
    ticket_number: str
    title: str
    description: str
    department: str
    priority: str
    priority_score: float
    estimated_cost: float
    required_materials: List[str]
    repair_instructions: List[str]
    engineer_notes: str
    deadline: datetime
    formatted_due_date: str
    currency: str = "INR"


class EngineeringRepairTicketAIAgent:
    """
    Agentic Municipal Engineering Repair Work Order Generator.
    Automatically composes engineering work orders, technical repair instructions,
    material checklists, department routing, SLA deadlines, and PDF work order reports.
    """

    DEPARTMENT_MAP = {
        "pothole": "Roads & Bridges Engineering Division",
        "crack": "Pavement Maintenance Wing",
        "manhole": "Public Works & Sewerage Department",
        "waterlogging": "Storm Water Drainage Division",
        "sign": "Traffic Engineering & Signals Wing",
        "zebra": "Traffic Markings & Public Safety Unit",
    }

    def auto_generate_ticket(self, input_data: AutoGenerateTicketInput) -> GeneratedRepairTicketResult:
        ticket_number = f"WO-{secrets.token_hex(3).upper()}"
        hazard_lower = input_data.hazard_type.lower()

        # 1. Department Selection
        department = "Roads & Bridges Engineering Division"
        for key, dept in self.DEPARTMENT_MAP.items():
            if key in hazard_lower:
                department = dept
                break

        # 2. Priority & SLA Deadline Calculation
        if input_data.priority_score >= 80.0 or input_data.severity.upper() in ["CRITICAL", "HIGH"]:
            priority = "CRITICAL"
            sla_hours = 12
        elif input_data.priority_score >= 60.0:
            priority = "HIGH"
            sla_hours = 24
        elif input_data.priority_score >= 40.0:
            priority = "MEDIUM"
            sla_hours = 48
        else:
            priority = "LOW"
            sla_hours = 72

        deadline = datetime.now(timezone.utc) + timedelta(hours=sla_hours)
        formatted_due = deadline.strftime("%Y-%m-%d %H:%M UTC")

        # 3. Estimated Cost Calculation
        base_cost = max(5000.0, input_data.hazard_size_sq_m * 4500.0)
        if "manhole" in hazard_lower:
            base_cost = 14500.0
        estimated_cost = round(base_cost, 2)

        # 4. Required Materials & Instructions
        if "pothole" in hazard_lower or "crack" in hazard_lower:
            materials = [
                "Hot Mix Bituminous Asphalt (250 kg)",
                "Tack Coat Bitumen Primer (15 Liters)",
                "Crushed Stone Aggregate (100 kg)",
                "Vibratory Plate Compactor Equipment",
            ]
            instructions = [
                "Step 1: Mark a rectangular cut boundary extending 100mm beyond visible distress.",
                "Step 2: Excavate loose material to sound base layer and clean debris.",
                "Step 3: Apply tack coat primer evenly across bottom and vertical edges.",
                "Step 4: Place hot asphalt mix in maximum 50mm compacted layers.",
                "Step 5: Compact with vibratory roller until flush with existing pavement.",
            ]
        elif "manhole" in hazard_lower:
            materials = [
                "Standard Cast Iron Manhole Frame & Cover (45 kg)",
                "High Strength M30 Ready-Mix Concrete",
                "Fast-Setting Epoxy Sealant",
            ]
            instructions = [
                "Step 1: Erect safety barricades and warning lights around work site.",
                "Step 2: Remove damaged manhole frame and clear surrounding masonry.",
                "Step 3: Set new ductile iron frame to match existing road grade.",
                "Step 4: Pour M30 concrete surround and seal edges with epoxy mortar.",
            ]
        else:
            materials = [
                "Thermoplastic Road Marking Paint (15 Liters)",
                "Glass Micro-beads for Retro-reflectivity",
                "Airless Paint Spray Equipment",
            ]
            instructions = [
                "Step 1: Clean road surface using high-pressure air blower.",
                "Step 2: Apply thermoplastic paint at 180°C to specified line dimensions.",
                "Step 3: Broadcast glass beads immediately for retro-reflective night visibility.",
            ]

        # 5. AI Engineer Field Notes
        engineer_notes = (
            f"AI Engineering Work Order {ticket_number} generated for {input_data.hazard_type} "
            f"at {input_data.location_address}. Calculated Priority Score: {input_data.priority_score}/100. "
            f"Required SLA Completion Window: {sla_hours} Hours (Due: {formatted_due}). "
            f"Assigned to {department}."
        )

        title = f"Repair Work Order: {input_data.hazard_type} at {input_data.location_address}"
        description = (
            f"Automated engineering ticket for {input_data.hazard_type} "
            f"covering approximately {input_data.hazard_size_sq_m} sq.m surface area."
        )

        return GeneratedRepairTicketResult(
            ticket_number=ticket_number,
            title=title,
            description=description,
            department=department,
            priority=priority,
            priority_score=input_data.priority_score,
            estimated_cost=estimated_cost,
            required_materials=materials,
            repair_instructions=instructions,
            engineer_notes=engineer_notes,
            deadline=deadline,
            formatted_due_date=formatted_due,
            currency="INR",
        )
