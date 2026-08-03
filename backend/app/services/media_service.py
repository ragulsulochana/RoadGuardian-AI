import uuid
from uuid import UUID
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.repositories.media_repository import MediaRepository
from backend.app.schemas.media import UploadSessionCreate, UploadSessionResponse, MediaAssetResponse
from backend.database.models import MediaAsset
from backend.database.enums import MediaStatus, MediaType


ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"]
ALLOWED_VIDEO_TYPES = ["video/mp4", "video/webm", "video/quicktime"]
ALLOWED_AUDIO_TYPES = ["audio/mpeg", "audio/wav", "audio/ogg", "audio/webm", "audio/mp4"]


class MediaService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = MediaRepository(session)

    async def create_upload_session(
        self, organization_id: UUID, payload: UploadSessionCreate
    ) -> UploadSessionResponse:
        media_id = uuid.uuid4()
        object_key = f"orgs/{organization_id}/uploads/{media_id}_{payload.file_name}"
        
        media_asset = MediaAsset(
            id=media_id,
            organization_id=organization_id,
            object_key=object_key,
            media_type=payload.media_type,
            status=MediaStatus.PENDING,
            mime_type=payload.mime_type,
            file_size_bytes=payload.file_size_bytes,
        )
        await self.repo.create(media_asset)
        await self.session.commit()

        upload_url = f"http://localhost:9000/roadguardian-media/{object_key}?signature=mock_upload_sig"

        return UploadSessionResponse(
            upload_url=upload_url,
            object_key=object_key,
            media_id=media_id,
            expires_in_seconds=3600,
        )

    async def upload_direct_file(
        self, organization_id: UUID, file: UploadFile, media_type: MediaType
    ) -> MediaAssetResponse:
        media_id = uuid.uuid4()
        filename = file.filename or f"upload_{media_id}"
        object_key = f"orgs/{organization_id}/uploads/{media_id}_{filename}"

        contents = await file.read()
        file_size = len(contents)

        media_asset = MediaAsset(
            id=media_id,
            organization_id=organization_id,
            object_key=object_key,
            media_type=media_type,
            status=MediaStatus.READY,
            mime_type=file.content_type or "application/octet-stream",
            file_size_bytes=file_size,
        )
        await self.repo.create(media_asset)
        await self.session.commit()

        return MediaAssetResponse(
            id=media_asset.id,
            organization_id=media_asset.organization_id,
            object_key=media_asset.object_key,
            media_type=media_asset.media_type,
            status=media_asset.status,
            mime_type=media_asset.mime_type,
            file_size_bytes=media_asset.file_size_bytes,
            public_url=f"http://localhost:9000/roadguardian-media/{media_asset.object_key}",
            created_at=media_asset.created_at,
        )

    async def get_media_asset(self, media_id: UUID) -> MediaAssetResponse | None:
        asset = await self.repo.get_by_id(media_id)
        if not asset:
            return None
        return MediaAssetResponse(
            id=asset.id,
            organization_id=asset.organization_id,
            object_key=asset.object_key,
            media_type=asset.media_type,
            status=asset.status,
            mime_type=asset.mime_type,
            file_size_bytes=asset.file_size_bytes,
            public_url=f"http://localhost:9000/roadguardian-media/{asset.object_key}",
            created_at=asset.created_at,
        )
