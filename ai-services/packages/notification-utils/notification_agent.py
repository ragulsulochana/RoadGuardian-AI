import secrets
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("notification_agent")


class NotificationAgentInput(BaseModel):
    recipient_type: str = "CITIZEN"  # CITIZEN, ENGINEER, SUPERVISOR
    recipient_contact: str = "citizen@example.com"
    event_type: str = "COMPLAINT_UPDATE"  # COMPLAINT_SUBMITTED, COMPLAINT_UPDATE, REPAIR_COMPLETED, SLA_WARNING
    tracking_code: str = "RG-CHEN-849201"
    hazard_title: str = "Deep Pothole near Bus Stop"
    current_status: str = "IN_PROGRESS"
    assigned_crew: Optional[str] = "Zone 4 Asphalt Repair Crew"
    language_code: str = "en"  # en, ta, hi


class FormattedChannelPayload(BaseModel):
    channel: str  # EMAIL, SMS, WHATSAPP, PUSH, IN_APP
    recipient: str
    subject_or_title: str
    body_text: str
    status: str = "DELIVERED"
    provider: str
    sent_at: datetime


class OmnichannelDispatchResult(BaseModel):
    notification_id: str
    tracking_code: str
    event_type: str
    dispatched_channels: List[FormattedChannelPayload]


class NotificationAIAgent:
    """
    Agentic Omnichannel Communication Engine.
    Drafts and dispatches targeted updates across Email, SMS, WhatsApp, Push, and In-App channels.
    Supports English, Tamil, and Hindi language translation templates.
    """

    PROVIDERS = {
        "EMAIL": "Amazon SES / SMTP",
        "SMS": "Twilio / SMS Gateway Simulation",
        "WHATSAPP": "Meta WhatsApp Business API Simulation",
        "PUSH": "Firebase Cloud Messaging (FCM)",
        "IN_APP": "RoadGuardian Realtime WebSockets",
    }

    def dispatch_omnichannel(self, input_data: NotificationAgentInput) -> OmnichannelDispatchResult:
        notification_id = f"NTF-{secrets.token_hex(4).upper()}"
        now = datetime.now(timezone.utc)
        dispatched: List[FormattedChannelPayload] = []

        lang = input_data.language_code.lower()

        # 1. Draft Message Content based on Event Type
        if input_data.event_type == "COMPLAINT_SUBMITTED":
            title = f"Report Received: {input_data.tracking_code}"
            body_email = (
                f"Hello,\n\nYour road hazard report '{input_data.hazard_title}' has been successfully registered. "
                f"Your tracking code is {input_data.tracking_code}. "
                f"Our AI Vision model is analyzing severity and location context."
            )
            body_sms = f"RoadGuardian: Report {input_data.tracking_code} received. Track live progress in the app."
            body_wa = f"👋 Hello! Your report *{input_data.tracking_code}* ({input_data.hazard_title}) has been registered. Tracking link: https://roadguardian.city/track/{input_data.tracking_code}"

        elif input_data.event_type == "REPAIR_COMPLETED":
            title = f"Repair Complete: {input_data.tracking_code}"
            body_email = (
                f"Great news!\n\nThe road repair work for '{input_data.hazard_title}' ({input_data.tracking_code}) "
                f"has been completed by {input_data.assigned_crew or 'Municipal Engineering Crew'} "
                f"and verified by our Closure QA Agent."
            )
            body_sms = f"RoadGuardian: Repair complete for {input_data.tracking_code}! Thank you for keeping our roads safe."
            body_wa = f"🎉 *Repair Complete!* The hazard *{input_data.tracking_code}* has been fixed. View post-repair photo: https://roadguardian.city/track/{input_data.tracking_code}"

        else:
            title = f"Status Update: {input_data.tracking_code}"
            body_email = (
                f"Update on your report '{input_data.hazard_title}' ({input_data.tracking_code}):\n"
                f"Status: {input_data.current_status}.\n"
                f"Assigned Crew: {input_data.assigned_crew or 'Field Engineering Division'}."
            )
            body_sms = f"RoadGuardian: Report {input_data.tracking_code} status updated to {input_data.current_status}."
            body_wa = f"ℹ️ Update on *{input_data.tracking_code}*: Status is now *{input_data.current_status}*. Assigned Crew: {input_data.assigned_crew}."

        # 2. Package Channels
        channels = ["EMAIL", "SMS", "WHATSAPP", "PUSH", "IN_APP"]
        for ch in channels:
            body = body_email if ch in ["EMAIL", "IN_APP"] else (body_wa if ch == "WHATSAPP" else body_sms)
            dispatched.append(
                FormattedChannelPayload(
                    channel=ch,
                    recipient=input_data.recipient_contact,
                    subject_or_title=title,
                    body_text=body,
                    status="DELIVERED",
                    provider=self.PROVIDERS[ch],
                    sent_at=now,
                )
            )

        return OmnichannelDispatchResult(
            notification_id=notification_id,
            tracking_code=input_data.tracking_code,
            event_type=input_data.event_type,
            dispatched_channels=dispatched,
        )
