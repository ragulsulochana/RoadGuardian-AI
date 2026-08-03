from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.core.logging import log
from backend.database.enums import OrganizationStatus, OrganizationType
from backend.database.models import Organization, Role


class BootstrapService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_core_records(self) -> None:
        await self._ensure_default_organization()
        await self._ensure_default_roles()
        await self.session.commit()

    async def _ensure_default_organization(self) -> None:
        result = await self.session.execute(
            select(Organization).where(Organization.code == settings.default_organization_code)
        )
        organization = result.scalar_one_or_none()
        if organization is not None:
            return

        self.session.add(
            Organization(
                name="Default Municipal Operations",
                code=settings.default_organization_code,
                org_type=OrganizationType.MUNICIPALITY,
                status=OrganizationStatus.ACTIVE,
            )
        )
        log.info("default_organization_created", extra={"extra_data": {"code": settings.default_organization_code}})

    async def _ensure_default_roles(self) -> None:
        required_roles = {
            "citizen": ("Citizen", "Citizen report submitter"),
            "engineer": ("Engineer", "Municipal field engineer"),
            "supervisor": ("Supervisor", "Dispatch and queue supervisor"),
            "admin": ("Admin", "Municipal platform administrator"),
            "contractor": ("Contractor", "Third-party contractor user"),
            "system_agent": ("System Agent", "Automated service or agent identity"),
        }

        result = await self.session.execute(select(Role.key))
        existing_role_keys = set(result.scalars().all())

        for key, (name, description) in required_roles.items():
            if key in existing_role_keys:
                continue
            self.session.add(Role(key=key, name=name, description=description, is_system=True))
            log.info("default_role_created", extra={"extra_data": {"role_key": key}})
