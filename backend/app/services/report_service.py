import random
import string
from uuid import UUID
from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.repositories.complaint_repository import ComplaintRepository
from backend.app.repositories.media_repository import MediaRepository
from backend.app.schemas.report import (
    ComplaintCreate,
    ComplaintUpdate,
    ComplaintResponse,
    ComplaintStatusUpdate,
    ComplaintStatusTrackingResponse,
    ComplaintTimelineItem,
)
from backend.database.models import Complaint
from backend.database.enums import ComplaintStatus


def generate_tracking_code() -> str:
    letters = "".join(random.choices(string.ascii_uppercase, k=4))
    digits = "".join(random.choices(string.digits, k=6))
    return f"RG-{letters}-{digits}"


class ReportService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = ComplaintRepository(session)
        self.media_repo = MediaRepository(session)

    async def create_complaint(
        self, organization_id: UUID, payload: ComplaintCreate, user_id: UUID | None = None
    ) -> ComplaintResponse:
        tracking_code = generate_tracking_code()
        location_geom = from_shape(Point(payload.longitude, payload.latitude), srid=4326)

        complaint = Complaint(
            tracking_code=tracking_code,
            organization_id=organization_id,
            submitted_by_user_id=user_id,
            title=payload.title,
            description=payload.description,
            source=payload.source,
            status=ComplaintStatus.SUBMITTED,
            location=location_geom,
            address_text=payload.address_text,
            ward_id=payload.ward_id,
            contact_email=payload.contact_email,
            contact_phone=payload.contact_phone,
        )

        if payload.media_ids:
            media_assets = await self.media_repo.get_by_ids(payload.media_ids)
            complaint.media_assets = media_assets

        created = await self.repo.create(complaint)
        await self.session.commit()
        return await self.get_by_id(created.id)

    async def update_complaint(
        self, complaint_id: UUID, payload: ComplaintUpdate, user_id: UUID | None = None
    ) -> ComplaintResponse | None:
        complaint = await self.repo.get_by_id(complaint_id)
        if not complaint:
            return None

        if user_id and complaint.submitted_by_user_id and complaint.submitted_by_user_id != user_id:
            return None

        if payload.title is not None:
            complaint.title = payload.title
        if payload.description is not None:
            complaint.description = payload.description
        if payload.address_text is not None:
            complaint.address_text = payload.address_text
        if payload.latitude is not None and payload.longitude is not None:
            complaint.location = from_shape(Point(payload.longitude, payload.latitude), srid=4326)
        if payload.ward_id is not None:
            complaint.ward_id = payload.ward_id
        if payload.media_ids is not None:
            media_assets = await self.media_repo.get_by_ids(payload.media_ids)
            complaint.media_assets = media_assets

        await self.repo.update(complaint)
        await self.session.commit()
        return self._to_response(complaint)

    async def delete_complaint(self, complaint_id: UUID, user_id: UUID | None = None) -> bool:
        complaint = await self.repo.get_by_id(complaint_id)
        if not complaint:
            return False

        if user_id and complaint.submitted_by_user_id and complaint.submitted_by_user_id != user_id:
            return False

        await self.repo.delete(complaint)
        await self.session.commit()
        return True

    async def get_by_id(self, complaint_id: UUID) -> ComplaintResponse | None:
        complaint = await self.repo.get_by_id(complaint_id)
        if not complaint:
            return None
        return self._to_response(complaint)

    async def get_by_tracking_code(self, tracking_code: str) -> ComplaintResponse | None:
        complaint = await self.repo.get_by_tracking_code(tracking_code)
        if not complaint:
            return None
        return self._to_response(complaint)

    async def get_tracking_timeline(
        self, tracking_code: str
    ) -> ComplaintStatusTrackingResponse | None:
        complaint = await self.repo.get_by_tracking_code(tracking_code)
        if not complaint:
            return None

        timeline = [
            ComplaintTimelineItem(
                status="SUBMITTED",
                label="Complaint Submitted",
                timestamp=complaint.created_at,
                is_completed=True,
                notes="Citizen report received and registered.",
            ),
            ComplaintTimelineItem(
                status="AI_TRIAGED",
                label="AI Vision Analysis & Verification",
                timestamp=complaint.created_at,
                is_completed=complaint.status != ComplaintStatus.SUBMITTED,
                notes="AI Vision model detected hazard type and assigned initial severity score.",
            ),
            ComplaintTimelineItem(
                status="WORK_ORDER_ASSIGNED",
                label="Work Order Created & Dispatched",
                timestamp=complaint.updated_at if complaint.status != ComplaintStatus.SUBMITTED else None,
                is_completed=complaint.status in [ComplaintStatus.TRIAGED, ComplaintStatus.CLOSED, ComplaintStatus.REJECTED],
                notes="Work order dispatched to municipal engineering crew.",
            ),
            ComplaintTimelineItem(
                status="CLOSED",
                label="Repair Complete & QA Verified",
                timestamp=complaint.updated_at if complaint.status == ComplaintStatus.CLOSED else None,
                is_completed=complaint.status == ComplaintStatus.CLOSED,
                notes="Closure QA confirmed hazard resolution.",
            ),
        ]

        return ComplaintStatusTrackingResponse(
            tracking_code=complaint.tracking_code,
            complaint_id=complaint.id,
            title=complaint.title,
            current_status=complaint.status,
            submitted_at=complaint.created_at,
            assigned_work_order=f"WO-{complaint.tracking_code.split('-')[-1]}",
            timeline=timeline,
        )

    async def list_user_history(
        self,
        user_id: UUID,
        limit: int = 20,
        offset: int = 0,
        status: ComplaintStatus | None = None,
        search: str | None = None,
    ) -> tuple[list[ComplaintResponse], int]:
        items, total = await self.repo.list_by_user(user_id, limit, offset, status, search)
        return [self._to_response(item) for item in items], total

    async def list_filtered_complaints(
        self,
        organization_id: UUID,
        limit: int = 20,
        offset: int = 0,
        status: ComplaintStatus | None = None,
        ward_id: UUID | None = None,
        search: str | None = None,
        sort_by: str = "created_at_desc",
    ) -> tuple[list[ComplaintResponse], int]:
        items, total = await self.repo.list_filtered(
            organization_id, limit, offset, status, ward_id, search, sort_by
        )
        return [self._to_response(item) for item in items], total

    async def update_status(
        self, complaint_id: UUID, payload: ComplaintStatusUpdate
    ) -> ComplaintResponse | None:
        complaint = await self.repo.get_by_id(complaint_id)
        if not complaint:
            return None
        complaint.status = payload.status
        await self.session.commit()
        return self._to_response(complaint)

    def _to_response(self, complaint: Complaint) -> ComplaintResponse:
        return ComplaintResponse(
            id=complaint.id,
            tracking_code=complaint.tracking_code,
            organization_id=complaint.organization_id,
            title=complaint.title,
            description=complaint.description,
            source=complaint.source,
            status=complaint.status,
            latitude=complaint.latitude,
            longitude=complaint.longitude,
            address_text=complaint.address_text,
            ward_id=complaint.ward_id,
            submitted_by_user_id=complaint.submitted_by_user_id,
            created_at=complaint.created_at,
            updated_at=complaint.updated_at,
            media_assets=[
                {
                    "id": m.id,
                    "organization_id": m.organization_id,
                    "object_key": m.object_key,
                    "media_type": m.media_type,
                    "status": m.status,
                    "mime_type": m.mime_type,
                    "file_size_bytes": m.file_size_bytes,
                    "public_url": f"http://localhost:9000/roadguardian-media/{m.object_key}",
                    "created_at": m.created_at,
                }
                for m in complaint.media_assets
            ],
        )
