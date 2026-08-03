from fastapi import APIRouter

from backend.app.api.v1.endpoints import (
    agents,
    analytics,
    auth,
    budget,
    costs,
    dispatch,
    geo,
    hazards,
    health,
    media,
    notifications,
    priorities,
    reports,
    roles,
    tickets,
    users,
)

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(roles.router, prefix="/roles", tags=["roles"])
api_router.include_router(media.router, prefix="/media", tags=["media"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(hazards.router, prefix="/hazards", tags=["hazards"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
api_router.include_router(costs.router, prefix="/costs", tags=["costs"])
api_router.include_router(priorities.router, prefix="/priorities", tags=["priorities"])
api_router.include_router(geo.router, prefix="/geo", tags=["geo"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])
api_router.include_router(budget.router, prefix="/budget", tags=["budget"])
api_router.include_router(dispatch.router, prefix="/dispatch", tags=["dispatch"])
