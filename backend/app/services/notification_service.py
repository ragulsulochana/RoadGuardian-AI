from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.schemas.notification import (
    NotificationCreate,
    NotificationResponse,
    OmnichannelDispatchRequest,
    OmnichannelDispatchResponse,
    ChannelDeliveryDTO,
)
from backend.app.services.ai_services_notification import NotificationAIAgent, NotificationAgentInput
from backend.database.models import Notification, NotificationDelivery
from backend.database.enums import NotificationStatus, DeliveryStatus, NotificationChannel


class NotificationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.agent = NotificationAIAgent()

    async def dispatch_omnichannel_notification(
        self, organization_id: UUID, payload: OmnichannelDispatchRequest
    ) -> OmnichannelDispatchResponse:
        agent_input = NotificationAgentInput(
            recipient_type=payload.recipient_type,
            recipient_contact=payload.recipient_contact,
            event_type=payload.event_type,
            tracking_code=payload.tracking_code,
            hazard_title=payload.hazard_title,
            current_status=payload.current_status,
            assigned_crew=payload.assigned_crew,
            language_code=payload.language_code,
        )
        result = self.agent.dispatch_omnichannel(agent_input)

        # Record in database for auditing
        notification = Notification(
            organization_id=organization_id,
            channel=NotificationChannel.EMAIL,
            status=NotificationStatus.SENT,
            title=result.dispatched_channels[0].subject_or_title,
            body=result.dispatched_channels[0].body_text,
        )
        self.session.add(notification)
        await self.session.flush()

        for item in result.dispatched_channels:
            delivery = NotificationDelivery(
                notification_id=notification.id,
                channel=NotificationChannel.EMAIL if item.channel == "EMAIL" else NotificationChannel.SMS,
                status=DeliveryStatus.DELIVERED,
                provider_name=item.provider,
            )
            self.session.add(delivery)
        await self.session.commit()

        channels_dto = [
            ChannelDeliveryDTO(
                channel=item.channel,
                recipient=item.recipient,
                subject_or_title=item.subject_or_title,
                body_text=item.body_text,
                status=item.status,
                provider=item.provider,
                sent_at=item.sent_at,
            )
            for item in result.dispatched_channels
        ]

        return OmnichannelDispatchResponse(
            notification_id=result.notification_id,
            tracking_code=result.tracking_code,
            event_type=result.event_type,
            dispatched_channels=channels_dto,
        )

    async def send_notification(
        self, organization_id: UUID, payload: NotificationCreate
    ) -> NotificationResponse:
        notification = Notification(
            organization_id=organization_id,
            recipient_user_id=payload.recipient_user_id,
            channel=payload.channel,
            status=NotificationStatus.SENT,
            title=payload.title,
            body=payload.body,
            metadata_json=payload.metadata_json,
        )
        self.session.add(notification)
        await self.session.flush()

        delivery = NotificationDelivery(
            notification_id=notification.id,
            channel=payload.channel,
            status=DeliveryStatus.DELIVERED,
            provider_name="MockProvider",
        )
        self.session.add(delivery)
        await self.session.commit()

        return NotificationResponse.model_validate(notification)

    async def list_notifications(self, organization_id: UUID) -> list[NotificationResponse]:
        stmt = (
            select(Notification)
            .where(Notification.organization_id == organization_id)
            .order_by(Notification.created_at.desc())
            .limit(50)
        )
        result = await self.session.execute(stmt)
        return [NotificationResponse.model_validate(n) for n in result.scalars().all()]
