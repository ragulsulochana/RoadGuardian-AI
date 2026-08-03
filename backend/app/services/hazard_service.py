import random
import string
from uuid import UUID
from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.repositories.hazard_repository import HazardRepository
from backend.app.schemas.hazard import (
    HazardCategoryResponse,
    HazardDetectionCreate,
    HazardDetectionResponse,
    HazardCaseResponse,
)
from backend.database.models import HazardDetection, HazardCase
from backend.database.enums import HazardStatus, HazardSeverity


def generate_canonical_code() -> str:
    digits = "".join(random.choices(string.digits, k=6))
    return f"HZ-{digits}"


class HazardService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = HazardRepository(session)

    async def get_categories(self) -> list[HazardCategoryResponse]:
        categories = await self.repo.get_categories()
        return [HazardCategoryResponse.model_validate(cat) for cat in categories]

    async def record_detection(
        self, organization_id: UUID, payload: HazardDetectionCreate
    ) -> HazardDetectionResponse:
        location_geom = None
        if payload.longitude is not None and payload.latitude is not None:
            location_geom = from_shape(Point(payload.longitude, payload.latitude), srid=4326)

        detection = HazardDetection(
            organization_id=organization_id,
            media_asset_id=payload.media_asset_id,
            category_id=payload.category_id,
            confidence=payload.confidence,
            severity=payload.severity,
            location=location_geom,
            bounding_box=payload.bounding_box,
            metadata_json=payload.metadata_json,
        )
        created_detection = await self.repo.create_detection(detection)

        # Auto-create or associate canonical HazardCase
        canonical_code = generate_canonical_code()
        case = HazardCase(
            canonical_code=canonical_code,
            organization_id=organization_id,
            category_id=payload.category_id,
            status=HazardStatus.NEW,
            severity=payload.severity,
            location=location_geom or from_shape(Point(0.0, 0.0), srid=4326),
            detection_count=1,
            complaint_count=0,
        )
        await self.repo.create_case(case)
        await self.session.commit()

        return HazardDetectionResponse(
            id=created_detection.id,
            organization_id=created_detection.organization_id,
            media_asset_id=created_detection.media_asset_id,
            category_id=created_detection.category_id,
            confidence=created_detection.confidence,
            severity=created_detection.severity,
            latitude=payload.latitude,
            longitude=payload.longitude,
            bounding_box=created_detection.bounding_box,
            created_at=created_detection.created_at,
        )

    async def list_cases(
        self, organization_id: UUID, limit: int = 50, offset: int = 0
    ) -> tuple[list[HazardCaseResponse], int]:
        cases, total = await self.repo.list_cases(organization_id, limit, offset)
        return [self._to_case_response(case) for case in cases], total

    async def get_case_by_id(self, case_id: UUID) -> HazardCaseResponse | None:
        case = await self.repo.get_case_by_id(case_id)
        if not case:
            return None
        return self._to_case_response(case)

    def _to_case_response(self, case: HazardCase) -> HazardCaseResponse:
        return HazardCaseResponse(
            id=case.id,
            canonical_code=case.canonical_code,
            organization_id=case.organization_id,
            category_id=case.category_id,
            ward_id=case.ward_id,
            status=case.status,
            severity=case.severity,
            latitude=case.latitude or 0.0,
            longitude=case.longitude or 0.0,
            address_text=case.address_text,
            detection_count=case.detection_count,
            complaint_count=case.complaint_count,
            created_at=case.created_at,
            updated_at=case.updated_at,
        )
