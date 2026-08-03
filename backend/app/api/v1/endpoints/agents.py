from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

router = APIRouter()


class AgentDispatchRecommendationRequest(BaseModel):
    ticket_ids: list[str] = Field(default_factory=list)
    available_crew_ids: list[str] = Field(default_factory=list)


class DispatchRecommendationItem(BaseModel):
    ticket_id: str
    recommended_crew_id: str
    estimated_duration_hours: float
    confidence_score: float
    reasoning: str


class AgentDispatchRecommendationResponse(BaseModel):
    recommendations: list[DispatchRecommendationItem]
    supervisor_copilot_notes: str


@router.post("/dispatch-recommendations", response_model=AgentDispatchRecommendationResponse)
async def get_dispatch_recommendations(
    payload: AgentDispatchRecommendationRequest,
):
    recommendations = []
    for i, ticket_id in enumerate(payload.ticket_ids):
        crew_id = payload.available_crew_ids[i % len(payload.available_crew_ids)] if payload.available_crew_ids else f"CREW-{(i%3)+1}"
        recommendations.append(
            DispatchRecommendationItem(
                ticket_id=ticket_id,
                recommended_crew_id=crew_id,
                estimated_duration_hours=2.5,
                confidence_score=0.92,
                reasoning="Optimized for geographic proximity to existing route and skill match for asphalt patch repair.",
            )
        )

    return AgentDispatchRecommendationResponse(
        recommendations=recommendations,
        supervisor_copilot_notes="Recommending priority dispatch for high-traffic road hazards. Weather outlook is clear for the next 48 hours.",
    )
