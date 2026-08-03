from uuid import UUID
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.schemas.dispatch import (
    DispatchRecommendationRequest,
    DispatchRecommendationResponse,
    DispatchNotificationItem,
)
from backend.app.services.ai_services_dispatch import DispatchAIAgent, DispatchAgentInput


class DispatchService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.agent = DispatchAIAgent()

    async def get_dispatch_recommendation(
        self, payload: DispatchRecommendationRequest
    ) -> DispatchRecommendationResponse:
        agent_input = DispatchAgentInput(
            ticket_id=payload.ticket_id,
            hazard_type=payload.hazard_type,
            location_address=payload.location_address,
            latitude=payload.latitude,
            longitude=payload.longitude,
            priority_score=payload.priority_score,
            severity=payload.severity,
        )
        recommendation = self.agent.optimize_dispatch(agent_input)

        notifications_dto = [
            DispatchNotificationItem(
                recipient_role=item["recipient_role"],
                recipient_name=item["recipient_name"],
                channel=item["channel"],
                title=item["title"],
                body=item["body"],
            )
            for item in recommendation.notification_payloads
        ]

        return DispatchRecommendationResponse(
            dispatch_id=recommendation.dispatch_id,
            ticket_id=recommendation.ticket_id,
            assigned_engineer_name=recommendation.assigned_engineer_name,
            assigned_engineer_id=recommendation.assigned_engineer_id,
            assigned_vehicle_code=recommendation.assigned_vehicle_code,
            assigned_repair_team=recommendation.assigned_repair_team,
            scheduled_dispatch_start=recommendation.scheduled_dispatch_start,
            scheduled_repair_completion=recommendation.scheduled_repair_completion,
            sla_deadline=recommendation.sla_deadline,
            route_travel_time_minutes=recommendation.route_travel_time_minutes,
            dispatch_notes=recommendation.dispatch_notes,
            notification_payloads=notifications_dto,
        )

    async def rank_priority_queue(
        self, tickets: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        return self.agent.rank_priority_queue(tickets)
