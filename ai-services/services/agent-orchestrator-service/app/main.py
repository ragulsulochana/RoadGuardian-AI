import sys
import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Ensure parent directory is in python path to import orchestrator and agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "ai-services", "packages", "geo-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "ai-services", "packages", "severity-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "ai-services", "packages", "cost-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "ai-services", "packages", "budget-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "ai-services", "packages", "ticket-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "ai-services", "packages", "dispatch-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "ai-services", "packages", "notification-utils"))

from orchestrator import MasterMultiAgentOrchestrator, OrchestratorPipelineInput, OrchestratorPipelineResult

app = FastAPI(
    title="RoadGuardian AI - Master Multi-Agent Orchestrator Service",
    version="1.0.0",
    description="Central multi-agent orchestrator managing Vision, Geo, Severity, Cost, Budget, Repair, Dispatch, Notification, and Analytics agents with retry mechanisms and monitoring.",
)

# Initialize Master Orchestrator Instance
master_orchestrator = MasterMultiAgentOrchestrator()


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "agent-orchestrator-service"}


@app.get("/orchestrator/metrics")
def get_metrics():
    return master_orchestrator.get_monitoring_metrics()


@app.post("/orchestrator/process-report", response_model=OrchestratorPipelineResult)
def process_report_multi_agent(input_data: OrchestratorPipelineInput):
    try:
        return master_orchestrator.run_end_to_end_pipeline(input_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Orchestration failure: {str(e)}")


# ---------------------------------------------------------
# Legacy Individual Agent Endpoints
# ---------------------------------------------------------
class TriageAgentRequest(BaseModel):
    hazard_type: str
    severity: str
    location_description: Optional[str] = None
    nearby_school_or_hospital: bool = False
    traffic_density: str = "medium"


class TriageAgentResponse(BaseModel):
    agent_name: str = "Triage and Prioritization Agent"
    priority_level: str
    recommended_sla_hours: int
    triage_summary: str
    requires_human_approval: bool


@app.post("/agents/triage", response_model=TriageAgentResponse)
def run_triage_agent(request: TriageAgentRequest):
    priority = "MEDIUM"
    sla = 48
    human_approval = False

    if request.severity.upper() in ["HIGH", "CRITICAL"] or request.nearby_school_or_hospital:
        priority = "CRITICAL"
        sla = 12
        human_approval = True
    elif request.traffic_density.lower() == "high":
        priority = "HIGH"
        sla = 24

    summary = (
        f"Triage Agent evaluated {request.hazard_type} ({request.severity} severity). "
        f"Assigned priority {priority} with SLA threshold of {sla} hours. "
        f"School/Hospital proximity: {request.nearby_school_or_hospital}."
    )

    return TriageAgentResponse(
        priority_level=priority,
        recommended_sla_hours=sla,
        triage_summary=summary,
        requires_human_approval=human_approval,
    )
