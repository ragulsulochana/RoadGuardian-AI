import logging
from typing import Dict, Any, List
from pydantic import BaseModel, Field

logger = logging.getLogger("severity_agent")


class SeverityAgentInput(BaseModel):
    hazard_type: str = "Pothole"
    hazard_size_sq_m: float = Field(default=1.5, ge=0.0)
    road_category: str = Field(default="Arterial Road", description="Highway, Arterial Road, Collector Road, Local Street")
    traffic_density: str = Field(default="High", description="Low, Medium, High, Extreme")
    school_distance_meters: float = Field(default=500.0, ge=0.0)
    hospital_distance_meters: float = Field(default=1000.0, ge=0.0)
    accident_history_count: int = Field(default=2, ge=0)
    rainfall_mm: float = Field(default=15.0, ge=0.0)
    weather_condition: str = Field(default="Heavy Rain", description="Clear, Light Rain, Heavy Rain, Storm")
    population_density: int = Field(default=8500, ge=0, description="People per sq.km")


class SeverityAgentResult(BaseModel):
    priority_score: float = Field(ge=0.0, le=100.0)
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    criticality: str  # Routine, Urgent, Emergency, Immediate Action Required
    recommended_sla_hours: int
    explainable_ai_reasons: List[str]


class SeverityAIAgent:
    """
    Agentic Multi-Factor Severity & Risk Assessment Engine for Municipal Infrastructure.
    Calculates multi-dimensional risk index using physical hazard metrics, road hierarchy,
    vulnerable zones (schools/hospitals), accident history, weather, and demographics.
    """

    ROAD_WEIGHTS = {
        "HIGHWAY": 25.0,
        "ARTERIAL ROAD": 20.0,
        "COLLECTOR ROAD": 12.0,
        "LOCAL STREET": 5.0,
    }

    TRAFFIC_WEIGHTS = {
        "EXTREME": 20.0,
        "HIGH": 15.0,
        "MEDIUM": 8.0,
        "LOW": 2.0,
    }

    def evaluate_severity(self, input_data: SeverityAgentInput) -> SeverityAgentResult:
        base_score = 0.0
        reasons = []

        # 1. Hazard Size Impact
        size_score = min(25.0, input_data.hazard_size_sq_m * 8.0)
        base_score += size_score
        if input_data.hazard_size_sq_m > 2.0:
            reasons.append(f"Large physical hazard dimensions ({input_data.hazard_size_sq_m} sq.m surface area).")
        elif input_data.hazard_size_sq_m > 0.8:
            reasons.append(f"Moderate hazard dimensions ({input_data.hazard_size_sq_m} sq.m).")

        # 2. Road Category Hierarchy
        road_key = input_data.road_category.upper()
        road_score = self.ROAD_WEIGHTS.get(road_key, 10.0)
        base_score += road_score
        if road_score >= 20.0:
            reasons.append(f"High-speed primary thoroughfare ({input_data.road_category}).")

        # 3. Traffic Density
        traffic_key = input_data.traffic_density.upper()
        traffic_score = self.TRAFFIC_WEIGHTS.get(traffic_key, 5.0)
        base_score += traffic_score
        if traffic_score >= 15.0:
            reasons.append(f"Heavy commuter traffic volume ({input_data.traffic_density} density).")

        # 4. Proximity to Vulnerable Infrastructure (Schools & Hospitals)
        if input_data.school_distance_meters <= 150.0:
            base_score += 15.0
            reasons.append(f"High pedestrian risk: Located within {int(input_data.school_distance_meters)}m of a School Zone.")
        elif input_data.school_distance_meters <= 400.0:
            base_score += 8.0
            reasons.append(f"School proximity zone ({int(input_data.school_distance_meters)}m away).")

        if input_data.hospital_distance_meters <= 200.0:
            base_score += 12.0
            reasons.append(f"Emergency corridor risk: Located within {int(input_data.hospital_distance_meters)}m of a Hospital.")

        # 5. Accident History
        if input_data.accident_history_count >= 3:
            base_score += 12.0
            reasons.append(f"High-frequency accident hotspot ({input_data.accident_history_count} recorded incidents on segment).")
        elif input_data.accident_history_count >= 1:
            base_score += 5.0

        # 6. Weather & Rainfall Exposure
        if input_data.rainfall_mm > 30.0 or input_data.weather_condition.upper() in ["HEAVY RAIN", "STORM"]:
            base_score += 10.0
            reasons.append(f"Severe weather risk: Monsoon/Heavy rainfall ({input_data.rainfall_mm}mm) accelerating road degradation.")
        elif input_data.rainfall_mm > 10.0:
            base_score += 4.0

        # 7. Population Density
        if input_data.population_density >= 10000:
            base_score += 6.0
            reasons.append(f"Dense urban population district ({input_data.population_density} residents/sq.km).")

        # Final Score Normalization (0 - 100)
        final_score = min(100.0, max(0.0, round(base_score, 1)))

        # Determine Risk Level & Criticality Classification
        if final_score >= 80.0:
            risk_level = "CRITICAL"
            criticality = "Immediate Action Required"
            sla_hours = 12
        elif final_score >= 60.0:
            risk_level = "HIGH"
            criticality = "Emergency"
            sla_hours = 24
        elif final_score >= 40.0:
            risk_level = "MEDIUM"
            criticality = "Urgent"
            sla_hours = 48
        else:
            risk_level = "LOW"
            criticality = "Routine"
            sla_hours = 72

        return SeverityAgentResult(
            priority_score=final_score,
            risk_level=risk_level,
            criticality=criticality,
            recommended_sla_hours=sla_hours,
            explainable_ai_reasons=reasons,
        )
