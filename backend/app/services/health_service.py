from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.db import ping_database
from backend.app.core.redis import get_redis_client
from backend.app.schemas.common import HealthCheckResponse


class HealthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def readiness(self) -> HealthCheckResponse:
        database_status = "ok"
        redis_status = "ok"

        try:
            await ping_database(self.session)
        except Exception:
            database_status = "error"

        redis = get_redis_client()
        try:
            if redis is None:
                redis_status = "error"
            else:
                await redis.ping()
        except Exception:
            redis_status = "error"

        overall_status = "ok" if database_status == "ok" and redis_status == "ok" else "degraded"
        return HealthCheckResponse(status=overall_status, database=database_status, redis=redis_status)
