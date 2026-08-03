from enum import Enum


class OrganizationType(str, Enum):
    MUNICIPALITY = "municipality"
    CONTRACTOR = "contractor"
    UTILITY = "utility"
    DEPARTMENT = "department"


class OrganizationStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class UserType(str, Enum):
    CITIZEN = "citizen"
    ENGINEER = "engineer"
    SUPERVISOR = "supervisor"
    ADMIN = "admin"
    CONTRACTOR = "contractor"
    SYSTEM_AGENT = "system_agent"


class UserStatus(str, Enum):
    INVITED = "invited"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DISABLED = "disabled"


class VerificationStatus(str, Enum):
    UNVERIFIED = "unverified"
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"


class ReportSource(str, Enum):
    CITIZEN_PORTAL = "citizen_portal"
    MOBILE_APP = "mobile_app"
    DRONE = "drone"
    FIXED_CAMERA = "fixed_camera"
    MUNICIPAL_VEHICLE = "municipal_vehicle"
    CALL_CENTER = "call_center"
    API = "api"


class ComplaintStatus(str, Enum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    MERGED = "merged"
    CONVERTED_TO_TICKET = "converted_to_ticket"
    REJECTED = "rejected"
    CLOSED = "closed"


class MediaType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"


class MediaStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    ANALYZED = "analyzed"
    FAILED = "failed"
    ARCHIVED = "archived"


class HazardSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class HazardStatus(str, Enum):
    DETECTED = "detected"
    PENDING_REVIEW = "pending_review"
    CONFIRMED = "confirmed"
    REJECTED = "rejected"
    MERGED = "merged"
    TICKETED = "ticketed"
    RESOLVED = "resolved"


class PriorityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"
    EMERGENCY = "emergency"


class TicketStatus(str, Enum):
    DRAFT = "draft"
    OPEN = "open"
    APPROVED = "approved"
    ASSIGNED = "assigned"
    EN_ROUTE = "en_route"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    CLOSED = "closed"
    CANCELLED = "cancelled"
    REOPENED = "reopened"


class AssignmentStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EN_ROUTE = "en_route"
    ON_SITE = "on_site"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class NotificationChannel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    WHATSAPP = "whatsapp"
    PUSH = "push"
    WEBHOOK = "webhook"
    IN_APP = "in_app"


class NotificationStatus(str, Enum):
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    READ = "read"


class BudgetStatus(str, Enum):
    DRAFT = "draft"
    APPROVED = "approved"
    ACTIVE = "active"
    EXHAUSTED = "exhausted"
    CLOSED = "closed"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    AUTO_APPROVED = "auto_approved"


class EvidenceType(str, Enum):
    BEFORE_REPAIR = "before_repair"
    DURING_REPAIR = "during_repair"
    AFTER_REPAIR = "after_repair"
    QA_REINSPECTION = "qa_reinspection"


class AuditActorType(str, Enum):
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"


class CostEstimateStatus(str, Enum):
    DRAFT = "draft"
    PROPOSED = "proposed"
    APPROVED = "approved"
    SUPERSEDED = "superseded"


class RepairActionStatus(str, Enum):
    PLANNED = "planned"
    APPROVED = "approved"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
