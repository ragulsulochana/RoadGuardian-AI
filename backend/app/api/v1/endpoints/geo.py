from uuid import UUID
from fastapi import APIRouter, Depends, File, UploadFile, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session
from backend.app.schemas.geo import WardResponse, LocationQuery, HazardHotspotResponse
from backend.app.services.geo_service import GeoService

router = APIRouter()


class ReverseGeocodeRequest(BaseModel):
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)


class DuplicateCheckRequest(BaseModel):
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    radius_meters: float = Field(default=100.0, gt=0.0, le=5000.0)


@router.post("/exif-extract")
async def extract_gps_from_photo(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(db_session),
):
    contents = await file.read()
    service = GeoService(session)
    return await service.extract_gps_from_file(contents)


@router.post("/reverse-geocode")
async def reverse_geocode(
    payload: ReverseGeocodeRequest,
    session: AsyncSession = Depends(db_session),
):
    service = GeoService(session)
    return await service.reverse_geocode_location(payload.latitude, payload.longitude)


@router.post("/nearest-depot")
async def find_nearest_depot(
    payload: ReverseGeocodeRequest,
    session: AsyncSession = Depends(db_session),
):
    service = GeoService(session)
    return await service.find_nearest_depot(payload.latitude, payload.longitude)


@router.post("/duplicates")
async def check_spatial_duplicates(
    payload: DuplicateCheckRequest,
    session: AsyncSession = Depends(db_session),
):
    service = GeoService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.find_duplicate_complaints(
        org_id, payload.latitude, payload.longitude, payload.radius_meters
    )


@router.get("/leaflet-geojson")
async def get_leaflet_geojson(
    session: AsyncSession = Depends(db_session),
):
    service = GeoService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.get_leaflet_geojson(org_id)


@router.get("/wards", response_model=list[WardResponse])
async def list_wards(
    session: AsyncSession = Depends(db_session),
):
    service = GeoService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.list_wards(org_id)


@router.post("/hotspots", response_model=list[HazardHotspotResponse])
async def query_hotspots(
    query: LocationQuery,
    session: AsyncSession = Depends(db_session),
):
    service = GeoService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.query_hotspots(org_id, query)
