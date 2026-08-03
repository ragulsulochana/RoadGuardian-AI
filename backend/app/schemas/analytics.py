from pydantic import BaseModel, Field
from typing import List, Dict


class EngineerPerformanceDTO(BaseModel):
    engineer_id: str
    engineer_name: str
    department: str
    tickets_resolved: int
    avg_resolution_hours: float
    qa_quality_score: float
    status: str


class WardHeatmapDTO(BaseModel):
    ward_id: str
    ward_name: str
    latitude: float
    longitude: float
    hazard_intensity_score: float
    active_complaints_count: int
    risk_level: str


class MonthlyTrendDTO(BaseModel):
    month: str
    complaints_reported: int
    complaints_resolved: int
    avg_resolution_hours: float


class FullAnalyticsDashboardResponse(BaseModel):
    total_complaints: int
    pending_complaints: int
    completed_complaints: int
    critical_hazards: int
    budget_allocated_inr: float
    budget_spent_inr: float
    budget_utilization_percentage: float
    engineers_performance: List[EngineerPerformanceDTO]
    ward_heatmaps: List[WardHeatmapDTO]
    monthly_trends: List[MonthlyTrendDTO]
    hazard_category_distribution: Dict[str, int]


class DashboardOverviewResponse(BaseModel):
    total_complaints: int = 0
    pending_complaints: int = 0
    total_hazard_cases: int = 0
    critical_hazard_cases: int = 0
    total_tickets: int = 0
    tickets_in_progress: int = 0
    tickets_closed: int = 0
    avg_resolution_time_hours: float = 0.0
    active_engineers_count: int = 0
    budget_allocated: float = 0.0
    budget_spent: float = 0.0


class PriorityCalculationRequest(BaseModel):
    hazard_case_id: str = "HZ-90412"
    hazard_type: str = "Pothole"
    hazard_size_sq_m: float = Field(default=1.5, ge=0.0)
    road_category: str = Field(default="Arterial Road", description="Highway, Arterial Road, Collector Road, Local Street")
    traffic_density: str = Field(default="High", description="Low, Medium, High, Extreme")
    school_distance_meters: float = Field(default=120.0, ge=0.0)
    hospital_distance_meters: float = Field(default=450.0, ge=0.0)
    accident_history_count: int = Field(default=3, ge=0)
    rainfall_mm: float = Field(default=25.0, ge=0.0)
    weather_condition: str = Field(default="Heavy Rain", description="Clear, Light Rain, Heavy Rain, Storm")
    population_density: int = Field(default=12000, ge=0, description="People per sq.km")


class PriorityCalculationResponse(BaseModel):
    hazard_case_id: str
    priority_score: float = Field(ge=0.0, le=100.0)
    priority_level: str
    criticality: str
    recommended_sla_hours: int
    reasoning: list[str] = Field(default_factory=list)
