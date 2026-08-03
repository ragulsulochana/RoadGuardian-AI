from backend.app.schemas.analytics import PriorityCalculationRequest, PriorityCalculationResponse
from backend.app.services.ai_services_severity import SeverityAIAgent, SeverityAgentInput


class PriorityService:
    def __init__(self):
        self.agent = SeverityAIAgent()

    def calculate_priority(
        self, request: PriorityCalculationRequest
    ) -> PriorityCalculationResponse:
        agent_input = SeverityAgentInput(
            hazard_type=request.hazard_type,
            hazard_size_sq_m=request.hazard_size_sq_m,
            road_category=request.road_category,
            traffic_density=request.traffic_density,
            school_distance_meters=request.school_distance_meters,
            hospital_distance_meters=request.hospital_distance_meters,
            accident_history_count=request.accident_history_count,
            rainfall_mm=request.rainfall_mm,
            weather_condition=request.weather_condition,
            population_density=request.population_density,
        )

        result = self.agent.evaluate_severity(agent_input)

        return PriorityCalculationResponse(
            hazard_case_id=request.hazard_case_id,
            priority_score=result.priority_score,
            priority_level=result.risk_level,
            criticality=result.criticality,
            recommended_sla_hours=result.recommended_sla_hours,
            reasoning=result.explainable_ai_reasons,
        )
