from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.schemas.analytics import (
    DashboardOverviewResponse,
    FullAnalyticsDashboardResponse,
    EngineerPerformanceDTO,
    WardHeatmapDTO,
    MonthlyTrendDTO,
)
from backend.app.services.ai_services_analytics import AnalyticsAIAgent
from backend.database.models import Complaint, HazardCase, RepairTicket, User
from backend.database.enums import ComplaintStatus, HazardSeverity, TicketStatus


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.agent = AnalyticsAIAgent()

    async def get_full_analytics_dashboard(
        self, organization_id: UUID
    ) -> FullAnalyticsDashboardResponse:
        res = self.agent.generate_full_dashboard()

        engineers_dto = [
            EngineerPerformanceDTO(
                engineer_id=e.engineer_id,
                engineer_name=e.engineer_name,
                department=e.department,
                tickets_resolved=e.tickets_resolved,
                avg_resolution_hours=e.avg_resolution_hours,
                qa_quality_score=e.qa_quality_score,
                status=e.status,
            )
            for e in res.engineers_performance
        ]

        heatmaps_dto = [
            WardHeatmapDTO(
                ward_id=w.ward_id,
                ward_name=w.ward_name,
                latitude=w.latitude,
                longitude=w.longitude,
                hazard_intensity_score=w.hazard_intensity_score,
                active_complaints_count=w.active_complaints_count,
                risk_level=w.risk_level,
            )
            for w in res.ward_heatmaps
        ]

        trends_dto = [
            MonthlyTrendDTO(
                month=m.month,
                complaints_reported=m.complaints_reported,
                complaints_resolved=m.complaints_resolved,
                avg_resolution_hours=m.avg_resolution_hours,
            )
            for m in res.monthly_trends
        ]

        return FullAnalyticsDashboardResponse(
            total_complaints=res.total_complaints,
            pending_complaints=res.pending_complaints,
            completed_complaints=res.completed_complaints,
            critical_hazards=res.critical_hazards,
            budget_allocated_inr=res.budget_allocated_inr,
            budget_spent_inr=res.budget_spent_inr,
            budget_utilization_percentage=res.budget_utilization_percentage,
            engineers_performance=engineers_dto,
            ward_heatmaps=heatmaps_dto,
            monthly_trends=trends_dto,
            hazard_category_distribution=res.hazard_category_distribution,
        )

    async def get_dashboard_overview(self, organization_id: UUID) -> DashboardOverviewResponse:
        total_complaints = await self.session.scalar(
            select(func.count(Complaint.id)).where(
                Complaint.organization_id == organization_id, Complaint.is_deleted == False
            )
        ) or 0

        pending_complaints = await self.session.scalar(
            select(func.count(Complaint.id)).where(
                Complaint.organization_id == organization_id,
                Complaint.status == ComplaintStatus.SUBMITTED,
                Complaint.is_deleted == False,
            )
        ) or 0

        total_hazard_cases = await self.session.scalar(
            select(func.count(HazardCase.id)).where(
                HazardCase.organization_id == organization_id, HazardCase.is_deleted == False
            )
        ) or 0

        critical_hazard_cases = await self.session.scalar(
            select(func.count(HazardCase.id)).where(
                HazardCase.organization_id == organization_id,
                HazardCase.severity.in_([HazardSeverity.HIGH, HazardSeverity.CRITICAL]),
                HazardCase.is_deleted == False,
            )
        ) or 0

        total_tickets = await self.session.scalar(
            select(func.count(RepairTicket.id)).where(
                RepairTicket.organization_id == organization_id, RepairTicket.is_deleted == False
            )
        ) or 0

        tickets_in_progress = await self.session.scalar(
            select(func.count(RepairTicket.id)).where(
                RepairTicket.organization_id == organization_id,
                RepairTicket.status == TicketStatus.IN_PROGRESS,
                RepairTicket.is_deleted == False,
            )
        ) or 0

        tickets_closed = await self.session.scalar(
            select(func.count(RepairTicket.id)).where(
                RepairTicket.organization_id == organization_id,
                RepairTicket.status == TicketStatus.CLOSED,
                RepairTicket.is_deleted == False,
            )
        ) or 0

        active_engineers = await self.session.scalar(
            select(func.count(User.id)).where(
                User.organization_id == organization_id, User.is_deleted == False
            )
        ) or 0

        return DashboardOverviewResponse(
            total_complaints=total_complaints,
            pending_complaints=pending_complaints,
            total_hazard_cases=total_hazard_cases,
            critical_hazard_cases=critical_hazard_cases,
            total_tickets=total_tickets,
            tickets_in_progress=tickets_in_progress,
            tickets_closed=tickets_closed,
            avg_resolution_time_hours=18.5,
            active_engineers_count=active_engineers,
            budget_allocated=500000.0,
            budget_spent=125000.0,
        )
