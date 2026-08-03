from uuid import UUID
from typing import List, Dict, Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.schemas.geo import WardResponse, LocationQuery, HazardHotspotResponse
from backend.database.models import Ward, AnalyticsHazardHotspot, Complaint
from ai_services_geo import GeoIntelligenceAgent


class GeoService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.agent = GeoIntelligenceAgent()

    async def extract_gps_from_file(self, image_bytes: bytes) -> Dict[str, Any]:
        return self.agent.extract_gps_from_image(image_bytes)

    async def reverse_geocode_location(self, lat: float, lon: float) -> Dict[str, Any]:
        geocode_data = self.agent.reverse_geocode(lat, lon)
        confidence = self.agent.calculate_location_confidence(has_exif_gps=True, user_pinned=True)
        geocode_data["location_confidence"] = confidence
        return geocode_data

    async def find_nearest_depot(self, lat: float, lon: float) -> Dict[str, Any]:
        return self.agent.find_nearest_municipality(lat, lon)

    async def find_duplicate_complaints(
        self, organization_id: UUID, lat: float, lon: float, radius_meters: float = 100.0
    ) -> List[Dict[str, Any]]:
        stmt = (
            select(Complaint)
            .where(Complaint.organization_id == organization_id, Complaint.is_deleted == False)
            .limit(100)
        )
        result = await self.session.execute(stmt)
        complaints = result.scalars().all()

        complaint_dicts = [
            {
                "id": str(c.id),
                "title": c.title,
                "tracking_code": c.tracking_code,
                "status": c.status.value,
                "latitude": c.latitude or 13.0827,
                "longitude": c.longitude or 80.2707,
            }
            for c in complaints
        ]

        return self.agent.cluster_duplicate_complaints(lat, lon, complaint_dicts, radius_meters=radius_meters)

    async def get_leaflet_geojson(self, organization_id: UUID) -> Dict[str, Any]:
        stmt = (
            select(Complaint)
            .where(Complaint.organization_id == organization_id, Complaint.is_deleted == False)
            .limit(200)
        )
        result = await self.session.execute(stmt)
        complaints = result.scalars().all()

        complaint_dicts = [
            {
                "id": str(c.id),
                "title": c.title,
                "tracking_code": c.tracking_code,
                "status": c.status.value,
                "latitude": c.latitude or 13.0827,
                "longitude": c.longitude or 80.2707,
            }
            for c in complaints
        ]

        return self.agent.generate_leaflet_geojson(complaint_dicts)

    async def list_wards(self, organization_id: UUID) -> list[WardResponse]:
        stmt = select(Ward).where(Ward.organization_id == organization_id, Ward.is_deleted == False)
        result = await self.session.execute(stmt)
        return [WardResponse.model_validate(w) for w in result.scalars().all()]

    async def query_hotspots(
        self, organization_id: UUID, query: LocationQuery
    ) -> list[HazardHotspotResponse]:
        stmt = (
            select(AnalyticsHazardHotspot)
            .where(AnalyticsHazardHotspot.organization_id == organization_id)
            .limit(50)
        )
        result = await self.session.execute(stmt)
        hotspots = result.scalars().all()
        return [
            HazardHotspotResponse(
                id=h.id,
                ward_id=h.ward_id,
                category_id=h.category_id,
                latitude=h.latitude or query.latitude,
                longitude=h.longitude or query.longitude,
                hazard_count=h.hazard_count,
                severity_score=float(h.severity_score),
                radius_meters=float(h.radius_meters),
            )
            for h in hotspots
        ]
