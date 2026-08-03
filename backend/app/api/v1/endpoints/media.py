from uuid import UUID
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session
from backend.app.schemas.media import UploadSessionCreate, UploadSessionResponse, MediaAssetResponse
from backend.app.services.media_service import (
    MediaService,
    ALLOWED_IMAGE_TYPES,
    ALLOWED_VIDEO_TYPES,
    ALLOWED_AUDIO_TYPES,
)
from backend.database.enums import MediaType

router = APIRouter()


@router.post("/upload-session", response_model=UploadSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_upload_session(
    payload: UploadSessionCreate,
    session: AsyncSession = Depends(db_session),
):
    service = MediaService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.create_upload_session(org_id, payload)


@router.post("/upload/image", response_model=MediaAssetResponse, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(db_session),
):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid image format. Supported types: {', '.join(ALLOWED_IMAGE_TYPES)}",
        )
    service = MediaService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.upload_direct_file(org_id, file, MediaType.IMAGE)


@router.post("/upload/video", response_model=MediaAssetResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(db_session),
):
    if file.content_type not in ALLOWED_VIDEO_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid video format. Supported types: {', '.join(ALLOWED_VIDEO_TYPES)}",
        )
    service = MediaService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.upload_direct_file(org_id, file, MediaType.VIDEO)


@router.post("/upload/voice", response_model=MediaAssetResponse, status_code=status.HTTP_201_CREATED)
async def upload_voice_complaint(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(db_session),
):
    if file.content_type not in ALLOWED_AUDIO_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid audio format. Supported types: {', '.join(ALLOWED_AUDIO_TYPES)}",
        )
    service = MediaService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.upload_direct_file(org_id, file, MediaType.AUDIO)


@router.get("/{media_id}", response_model=MediaAssetResponse)
async def get_media_asset(
    media_id: UUID,
    session: AsyncSession = Depends(db_session),
):
    service = MediaService(session)
    asset = await service.get_media_asset(media_id)
    if not asset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media asset not found")
    return asset
