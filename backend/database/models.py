from __future__ import annotations

from decimal import Decimal
from typing import List

from geoalchemy2 import Geography, Geometry
from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    PrimaryKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .enums import (
    ApprovalStatus,
    AssignmentStatus,
    AuditActorType,
    BudgetStatus,
    ComplaintStatus,
    CostEstimateStatus,
    EvidenceType,
    HazardSeverity,
    HazardStatus,
    MediaStatus,
    MediaType,
    NotificationChannel,
    NotificationStatus,
    OrganizationStatus,
    OrganizationType,
    PriorityLevel,
    RepairActionStatus,
    ReportSource,
    TicketStatus,
    UserStatus,
    UserType,
    VerificationStatus,
)
from .mixins import SoftDeleteMixin, TimestampAuditMixin, UUIDPrimaryKeyMixin


class Organization(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    org_type: Mapped[OrganizationType] = mapped_column(
        SqlEnum(OrganizationType, name="organization_type_enum"),
        nullable=False,
    )
    status: Mapped[OrganizationStatus] = mapped_column(
        SqlEnum(OrganizationStatus, name="organization_status_enum"),
        nullable=False,
        server_default=text("'active'"),
    )
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    settings: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    departments: Mapped[List[Department]] = relationship(back_populates="organization")
    wards: Mapped[List[Ward]] = relationship(back_populates="organization")
    users: Mapped[List[User]] = relationship(back_populates="organization")
    complaints: Mapped[List[Complaint]] = relationship(back_populates="organization")
    hazard_cases: Mapped[List[HazardCase]] = relationship(back_populates="organization")
    fiscal_years: Mapped[List[FiscalYear]] = relationship(back_populates="organization")
    notifications: Mapped[List[Notification]] = relationship(back_populates="organization")


class Department(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "departments"
    __table_args__ = (
        UniqueConstraint("organization_id", "code", name="uq_departments_org_code"),
        Index("ix_departments_organization_id", "organization_id"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    organization: Mapped[Organization] = relationship(back_populates="departments")
    users: Mapped[List[User]] = relationship(back_populates="department")
    budget_accounts: Mapped[List[BudgetAccount]] = relationship(back_populates="department")
    repair_tickets: Mapped[List[RepairTicket]] = relationship(back_populates="department")


class Ward(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "wards"
    __table_args__ = (
        UniqueConstraint("organization_id", "code", name="uq_wards_org_code"),
        Index("ix_wards_organization_id", "organization_id"),
        Index("ix_wards_boundary_gist", "boundary", postgresql_using="gist"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    boundary: Mapped[object | None] = mapped_column(Geometry("MULTIPOLYGON", srid=4326), nullable=True)
    centroid: Mapped[object | None] = mapped_column(Geography("POINT", srid=4326), nullable=True)
    road_length_km: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)

    organization: Mapped[Organization] = relationship(back_populates="wards")
    users: Mapped[List[User]] = relationship(back_populates="ward")
    complaints: Mapped[List[Complaint]] = relationship(back_populates="ward")
    hazard_cases: Mapped[List[HazardCase]] = relationship(back_populates="ward")


class Role(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "roles"

    key: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_system: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("FALSE"))

    user_roles: Mapped[List[UserRole]] = relationship(back_populates="role")


class User(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        UniqueConstraint("phone", name="uq_users_phone"),
        UniqueConstraint("external_auth_subject", name="uq_users_external_auth_subject"),
        CheckConstraint(
            "(email IS NOT NULL AND email <> '') OR (phone IS NOT NULL AND phone <> '')",
            name="users_contact_required",
        ),
        Index("ix_users_organization_id", "organization_id"),
        Index("ix_users_department_id", "department_id"),
        Index("ix_users_ward_id", "ward_id"),
        Index("ix_users_user_type_status", "user_type", "status"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    department_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )
    ward_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("wards.id", ondelete="SET NULL"),
        nullable=True,
    )
    external_auth_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    user_type: Mapped[UserType] = mapped_column(SqlEnum(UserType, name="user_type_enum"), nullable=False)
    status: Mapped[UserStatus] = mapped_column(
        SqlEnum(UserStatus, name="user_status_enum"),
        nullable=False,
        server_default=text("'active'"),
    )
    verification_status: Mapped[VerificationStatus] = mapped_column(
        SqlEnum(VerificationStatus, name="verification_status_enum"),
        nullable=False,
        server_default=text("'unverified'"),
    )
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    language_code: Mapped[str] = mapped_column(String(10), nullable=False, server_default=text("'en'"))
    last_login_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    preferences: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    organization: Mapped[Organization] = relationship(back_populates="users")
    department: Mapped[Department | None] = relationship(back_populates="users")
    ward: Mapped[Ward | None] = relationship(back_populates="users")
    user_roles: Mapped[List[UserRole]] = relationship(back_populates="user")
    engineer_profile: Mapped[EngineerProfile | None] = relationship(back_populates="user", uselist=False)
    complaints: Mapped[List[Complaint]] = relationship(back_populates="submitted_by")


class UserRole(Base):
    __tablename__ = "user_roles"
    __table_args__ = (
        PrimaryKeyConstraint("user_id", "role_id", name="pk_user_roles"),
        Index("ix_user_roles_role_id", "role_id"),
    )

    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    role_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
    )
    assigned_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    assigned_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)

    user: Mapped[User] = relationship(back_populates="user_roles")
    role: Mapped[Role] = relationship(back_populates="user_roles")


class EngineerProfile(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "engineer_profiles"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_engineer_profiles_user_id"),
        UniqueConstraint("employee_code", name="uq_engineer_profiles_employee_code"),
        Index("ix_engineer_profiles_contractor_org_id", "contractor_organization_id"),
    )

    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    contractor_organization_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        nullable=True,
    )
    supervisor_user_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    employee_code: Mapped[str] = mapped_column(String(50), nullable=False)
    license_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    skill_tags: Mapped[list[str]] = mapped_column(
        ARRAY(String(50)),
        nullable=False,
        server_default=text("'{}'::varchar[]"),
    )
    max_concurrent_tickets: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("5"))
    is_field_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))

    user: Mapped[User] = relationship(back_populates="engineer_profile", foreign_keys=[user_id])


class Complaint(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "complaints"
    __table_args__ = (
        UniqueConstraint("tracking_code", name="uq_complaints_tracking_code"),
        CheckConstraint(
            "submitted_by_user_id IS NOT NULL OR contact_email IS NOT NULL OR contact_phone IS NOT NULL",
            name="complaints_contact_or_user_required",
        ),
        Index("ix_complaints_organization_id", "organization_id"),
        Index("ix_complaints_status_reported_at", "status", "reported_at"),
        Index("ix_complaints_location_gist", "location", postgresql_using="gist"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    submitted_by_user_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    ward_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("wards.id", ondelete="SET NULL"),
        nullable=True,
    )
    duplicate_of_complaint_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("complaints.id", ondelete="SET NULL"),
        nullable=True,
    )
    tracking_code: Mapped[str] = mapped_column(String(50), nullable=False)
    source: Mapped[ReportSource] = mapped_column(SqlEnum(ReportSource, name="report_source_enum"), nullable=False)
    status: Mapped[ComplaintStatus] = mapped_column(
        SqlEnum(ComplaintStatus, name="complaint_status_enum"),
        nullable=False,
        server_default=text("'submitted'"),
    )
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    language_code: Mapped[str] = mapped_column(String(10), nullable=False, server_default=text("'en'"))
    occurred_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reported_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    contact_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    address_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    location: Mapped[object | None] = mapped_column(Geography("POINT", srid=4326), nullable=True)
    location_accuracy_meters: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    attributes: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    organization: Mapped[Organization] = relationship(back_populates="complaints")
    submitted_by: Mapped[User | None] = relationship(back_populates="complaints")
    ward: Mapped[Ward | None] = relationship(back_populates="complaints")
    media_assets: Mapped[List[MediaAsset]] = relationship(back_populates="complaint")
    status_history: Mapped[List[ComplaintStatusHistory]] = relationship(back_populates="complaint")
    hazard_detections: Mapped[List[HazardDetection]] = relationship(back_populates="complaint")


class ComplaintStatusHistory(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "complaint_status_history"
    __table_args__ = (
        Index("ix_complaint_status_history_complaint_id", "complaint_id"),
        Index("ix_complaint_status_history_changed_at", "changed_at"),
    )

    complaint_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("complaints.id", ondelete="CASCADE"),
        nullable=False,
    )
    from_status: Mapped[ComplaintStatus | None] = mapped_column(
        SqlEnum(ComplaintStatus, name="complaint_status_enum"),
        nullable=True,
    )
    to_status: Mapped[ComplaintStatus] = mapped_column(
        SqlEnum(ComplaintStatus, name="complaint_status_enum"),
        nullable=False,
    )
    changed_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    changed_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    complaint: Mapped[Complaint] = relationship(back_populates="status_history")


class HazardCategory(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "hazard_categories"
    __table_args__ = (
        UniqueConstraint("code", name="uq_hazard_categories_code"),
        Index("ix_hazard_categories_is_active", "is_active"),
    )

    code: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    default_priority: Mapped[PriorityLevel] = mapped_column(
        SqlEnum(PriorityLevel, name="priority_level_enum"),
        nullable=False,
        server_default=text("'medium'"),
    )
    standard_unit: Mapped[str | None] = mapped_column(String(50), nullable=True)
    default_unit_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))

    hazard_detections: Mapped[List[HazardDetection]] = relationship(back_populates="category")
    hazard_cases: Mapped[List[HazardCase]] = relationship(back_populates="category")


class HazardCase(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "hazard_cases"
    __table_args__ = (
        UniqueConstraint("canonical_code", name="uq_hazard_cases_canonical_code"),
        Index("ix_hazard_cases_organization_id", "organization_id"),
        Index("ix_hazard_cases_status_severity", "status", "severity"),
        Index("ix_hazard_cases_location_gist", "location", postgresql_using="gist"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    category_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    ward_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("wards.id", ondelete="SET NULL"),
        nullable=True,
    )
    primary_complaint_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("complaints.id", ondelete="SET NULL"),
        nullable=True,
    )
    duplicate_of_case_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_cases.id", ondelete="SET NULL"),
        nullable=True,
    )
    canonical_code: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[HazardSeverity] = mapped_column(
        SqlEnum(HazardSeverity, name="hazard_severity_enum"),
        nullable=False,
    )
    status: Mapped[HazardStatus] = mapped_column(
        SqlEnum(HazardStatus, name="hazard_status_enum"),
        nullable=False,
        server_default=text("'detected'"),
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    location: Mapped[object | None] = mapped_column(Geography("POINT", srid=4326), nullable=True)
    address_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    road_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    lane_direction: Mapped[str | None] = mapped_column(String(100), nullable=True)
    first_detected_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    last_detected_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    confirmed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolution_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_risk_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    attributes: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    organization: Mapped[Organization] = relationship(back_populates="hazard_cases")
    category: Mapped[HazardCategory] = relationship(back_populates="hazard_cases")
    ward: Mapped[Ward | None] = relationship(back_populates="hazard_cases")
    media_assets: Mapped[List[MediaAsset]] = relationship(back_populates="hazard_case")
    complaint_links: Mapped[List[HazardCaseComplaint]] = relationship(back_populates="hazard_case")
    detection_links: Mapped[List[HazardCaseDetection]] = relationship(back_populates="hazard_case")
    priority_scores: Mapped[List[PriorityScore]] = relationship(back_populates="hazard_case")
    cost_estimates: Mapped[List[CostEstimate]] = relationship(back_populates="hazard_case")
    repair_tickets: Mapped[List[RepairTicket]] = relationship(back_populates="hazard_case")


class MediaAsset(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "media_assets"
    __table_args__ = (
        UniqueConstraint("object_key", name="uq_media_assets_object_key"),
        Index("ix_media_assets_complaint_id", "complaint_id"),
        Index("ix_media_assets_ticket_id", "ticket_id"),
        Index("ix_media_assets_hazard_case_id", "hazard_case_id"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    complaint_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("complaints.id", ondelete="CASCADE"),
        nullable=True,
    )
    hazard_case_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_cases.id", ondelete="SET NULL"),
        nullable=True,
    )
    ticket_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="SET NULL"),
        nullable=True,
    )
    closure_evidence_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_closure_evidence.id", ondelete="SET NULL"),
        nullable=True,
    )
    uploaded_by_user_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    media_type: Mapped[MediaType] = mapped_column(SqlEnum(MediaType, name="media_type_enum"), nullable=False)
    status: Mapped[MediaStatus] = mapped_column(
        SqlEnum(MediaStatus, name="media_status_enum"),
        nullable=False,
        server_default=text("'uploaded'"),
    )
    object_key: Mapped[str] = mapped_column(String(512), nullable=False)
    thumbnail_object_key: Mapped[str | None] = mapped_column(String(512), nullable=True)
    storage_bucket: Mapped[str] = mapped_column(String(255), nullable=False)
    checksum_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    width_px: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height_px: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_seconds: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    captured_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    attributes: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    complaint: Mapped[Complaint | None] = relationship(back_populates="media_assets")
    hazard_case: Mapped[HazardCase | None] = relationship(back_populates="media_assets")
    hazard_detections: Mapped[List[HazardDetection]] = relationship(back_populates="media_asset")
    ticket: Mapped[RepairTicket | None] = relationship(back_populates="media_assets")
    closure_evidence: Mapped[RepairClosureEvidence | None] = relationship(back_populates="media_assets")


class HazardDetection(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "hazard_detections"
    __table_args__ = (
        CheckConstraint("confidence >= 0 AND confidence <= 1", name="hazard_detections_confidence_range"),
        Index("ix_hazard_detections_complaint_id", "complaint_id"),
        Index("ix_hazard_detections_category_id", "category_id"),
        Index("ix_hazard_detections_media_asset_id", "media_asset_id"),
    )

    complaint_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("complaints.id", ondelete="CASCADE"),
        nullable=False,
    )
    media_asset_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("media_assets.id", ondelete="CASCADE"),
        nullable=False,
    )
    category_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    model_version: Mapped[str] = mapped_column(String(100), nullable=False)
    confidence: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    bbox_xmin: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    bbox_ymin: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    bbox_xmax: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    bbox_ymax: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    segmentation_area_sq_meters: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), nullable=True)
    estimated_depth_cm: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    frame_timestamp_seconds: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    detected_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    raw_output: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    complaint: Mapped[Complaint] = relationship(back_populates="hazard_detections")
    media_asset: Mapped[MediaAsset] = relationship(back_populates="hazard_detections")
    category: Mapped[HazardCategory] = relationship(back_populates="hazard_detections")
    case_links: Mapped[List[HazardCaseDetection]] = relationship(back_populates="hazard_detection")


class HazardCaseComplaint(Base):
    __tablename__ = "hazard_case_complaints"
    __table_args__ = (
        PrimaryKeyConstraint("hazard_case_id", "complaint_id", name="pk_hazard_case_complaints"),
        Index("ix_hazard_case_complaints_complaint_id", "complaint_id"),
    )

    hazard_case_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_cases.id", ondelete="CASCADE"),
        nullable=False,
    )
    complaint_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("complaints.id", ondelete="CASCADE"),
        nullable=False,
    )
    linked_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    link_type: Mapped[str] = mapped_column(String(50), nullable=False, server_default=text("'evidence'"))

    hazard_case: Mapped[HazardCase] = relationship(back_populates="complaint_links")
    complaint: Mapped[Complaint] = relationship()


class HazardCaseDetection(Base):
    __tablename__ = "hazard_case_detections"
    __table_args__ = (
        PrimaryKeyConstraint("hazard_case_id", "hazard_detection_id", name="pk_hazard_case_detections"),
        Index("ix_hazard_case_detections_detection_id", "hazard_detection_id"),
    )

    hazard_case_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_cases.id", ondelete="CASCADE"),
        nullable=False,
    )
    hazard_detection_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_detections.id", ondelete="CASCADE"),
        nullable=False,
    )
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("FALSE"))
    linked_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    hazard_case: Mapped[HazardCase] = relationship(back_populates="detection_links")
    hazard_detection: Mapped[HazardDetection] = relationship(back_populates="case_links")


class PriorityScore(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "priority_scores"
    __table_args__ = (
        CheckConstraint("total_score >= 0 AND total_score <= 100", name="priority_scores_total_score_range"),
        Index("ix_priority_scores_hazard_case_id", "hazard_case_id"),
        Index("ix_priority_scores_priority_level", "priority_level"),
    )

    hazard_case_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_cases.id", ondelete="CASCADE"),
        nullable=False,
    )
    priority_level: Mapped[PriorityLevel] = mapped_column(
        SqlEnum(PriorityLevel, name="priority_level_enum"),
        nullable=False,
    )
    total_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    severity_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    traffic_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    proximity_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    recurrence_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    weather_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    sla_deadline_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    recommended_response_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    scoring_version: Mapped[str] = mapped_column(String(100), nullable=False)
    justification: Mapped[str | None] = mapped_column(Text, nullable=True)

    hazard_case: Mapped[HazardCase] = relationship(back_populates="priority_scores")


class CostEstimate(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "cost_estimates"
    __table_args__ = (
        CheckConstraint("confidence_score >= 0 AND confidence_score <= 1", name="cost_estimates_confidence_range"),
        CheckConstraint("total_cost >= 0", name="cost_estimates_total_cost_nonnegative"),
        Index("ix_cost_estimates_hazard_case_id", "hazard_case_id"),
        Index("ix_cost_estimates_repair_ticket_id", "repair_ticket_id"),
    )

    hazard_case_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_cases.id", ondelete="CASCADE"),
        nullable=False,
    )
    repair_ticket_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="SET NULL"),
        nullable=True,
    )
    estimate_status: Mapped[CostEstimateStatus] = mapped_column(
        SqlEnum(CostEstimateStatus, name="cost_estimate_status_enum"),
        nullable=False,
        server_default=text("'draft'"),
    )
    currency_code: Mapped[str] = mapped_column(String(3), nullable=False, server_default=text("'USD'"))
    labor_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    material_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    equipment_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    traffic_control_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    contingency_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    total_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    estimated_duration_hours: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    confidence_score: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    estimation_method: Mapped[str] = mapped_column(String(100), nullable=False)
    rate_card_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    breakdown: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    hazard_case: Mapped[HazardCase] = relationship(back_populates="cost_estimates")
    repair_ticket: Mapped[RepairTicket | None] = relationship(back_populates="cost_estimates")


class FiscalYear(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "fiscal_years"
    __table_args__ = (
        UniqueConstraint("organization_id", "label", name="uq_fiscal_years_org_label"),
        CheckConstraint("ends_on > starts_on", name="fiscal_years_date_order"),
        Index("ix_fiscal_years_organization_id", "organization_id"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    label: Mapped[str] = mapped_column(String(30), nullable=False)
    starts_on: Mapped[Date] = mapped_column(Date, nullable=False)
    ends_on: Mapped[Date] = mapped_column(Date, nullable=False)
    status: Mapped[BudgetStatus] = mapped_column(
        SqlEnum(BudgetStatus, name="budget_status_enum"),
        nullable=False,
        server_default=text("'draft'"),
    )

    organization: Mapped[Organization] = relationship(back_populates="fiscal_years")
    budget_accounts: Mapped[List[BudgetAccount]] = relationship(back_populates="fiscal_year")


class BudgetAccount(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "budget_accounts"
    __table_args__ = (
        UniqueConstraint("organization_id", "fiscal_year_id", "code", name="uq_budget_accounts_org_year_code"),
        CheckConstraint("annual_budget >= 0", name="budget_accounts_annual_budget_nonnegative"),
        CheckConstraint("reserved_amount >= 0", name="budget_accounts_reserved_amount_nonnegative"),
        CheckConstraint("spent_amount >= 0", name="budget_accounts_spent_amount_nonnegative"),
        Index("ix_budget_accounts_department_id", "department_id"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    fiscal_year_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("fiscal_years.id", ondelete="CASCADE"),
        nullable=False,
    )
    department_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    currency_code: Mapped[str] = mapped_column(String(3), nullable=False, server_default=text("'USD'"))
    annual_budget: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    reserved_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    spent_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))

    fiscal_year: Mapped[FiscalYear] = relationship(back_populates="budget_accounts")
    department: Mapped[Department | None] = relationship(back_populates="budget_accounts")
    allocations: Mapped[List[BudgetAllocation]] = relationship(back_populates="budget_account")
    commitments: Mapped[List[BudgetCommitment]] = relationship(back_populates="budget_account")
    repair_tickets: Mapped[List[RepairTicket]] = relationship(back_populates="budget_account")


class BudgetAllocation(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "budget_allocations"
    __table_args__ = (
        CheckConstraint("allocated_amount >= 0", name="budget_allocations_allocated_amount_nonnegative"),
        CheckConstraint("used_amount >= 0", name="budget_allocations_used_amount_nonnegative"),
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="budget_allocations_date_order"),
        Index("ix_budget_allocations_budget_account_id", "budget_account_id"),
        Index("ix_budget_allocations_ward_id", "ward_id"),
    )

    budget_account_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("budget_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    ward_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("wards.id", ondelete="SET NULL"),
        nullable=True,
    )
    hazard_category_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    allocated_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    used_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    start_date: Mapped[Date] = mapped_column(Date, nullable=False)
    end_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    budget_account: Mapped[BudgetAccount] = relationship(back_populates="allocations")


class RepairTicket(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "repair_tickets"
    __table_args__ = (
        UniqueConstraint("ticket_number", name="uq_repair_tickets_ticket_number"),
        Index("ix_repair_tickets_hazard_case_id", "hazard_case_id"),
        Index("ix_repair_tickets_status_priority", "ticket_status", "priority_level"),
        Index("ix_repair_tickets_due_at", "due_at"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    hazard_case_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_cases.id", ondelete="RESTRICT"),
        nullable=False,
    )
    department_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )
    budget_account_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("budget_accounts.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_from_complaint_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("complaints.id", ondelete="SET NULL"),
        nullable=True,
    )
    approved_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    ticket_number: Mapped[str] = mapped_column(String(50), nullable=False)
    ticket_status: Mapped[TicketStatus] = mapped_column(
        SqlEnum(TicketStatus, name="ticket_status_enum"),
        nullable=False,
        server_default=text("'draft'"),
    )
    priority_level: Mapped[PriorityLevel] = mapped_column(
        SqlEnum(PriorityLevel, name="priority_level_enum"),
        nullable=False,
        server_default=text("'medium'"),
    )
    approval_status: Mapped[ApprovalStatus] = mapped_column(
        SqlEnum(ApprovalStatus, name="approval_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    assigned_team_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    due_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    scheduled_start_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    scheduled_end_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    blocked_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    reopened_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    actual_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    currency_code: Mapped[str] = mapped_column(String(3), nullable=False, server_default=text("'USD'"))
    closure_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    hazard_case: Mapped[HazardCase] = relationship(back_populates="repair_tickets")
    department: Mapped[Department | None] = relationship(back_populates="repair_tickets")
    budget_account: Mapped[BudgetAccount | None] = relationship(back_populates="repair_tickets")
    assignments: Mapped[List[TicketAssignment]] = relationship(back_populates="repair_ticket")
    approvals: Mapped[List[TicketApproval]] = relationship(back_populates="repair_ticket")
    actions: Mapped[List[RepairAction]] = relationship(back_populates="repair_ticket")
    closure_evidence: Mapped[List[RepairClosureEvidence]] = relationship(back_populates="repair_ticket")
    status_history: Mapped[List[TicketStatusHistory]] = relationship(back_populates="repair_ticket")
    cost_estimates: Mapped[List[CostEstimate]] = relationship(back_populates="repair_ticket")
    media_assets: Mapped[List[MediaAsset]] = relationship(back_populates="ticket")
    notifications: Mapped[List[Notification]] = relationship(back_populates="repair_ticket")


class BudgetCommitment(UUIDPrimaryKeyMixin, TimestampAuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "budget_commitments"
    __table_args__ = (
        CheckConstraint("committed_amount >= 0", name="budget_commitments_committed_amount_nonnegative"),
        CheckConstraint("approved_amount IS NULL OR approved_amount >= 0", name="budget_commitments_approved_amount_nonnegative"),
        Index("ix_budget_commitments_budget_account_id", "budget_account_id"),
        Index("ix_budget_commitments_repair_ticket_id", "repair_ticket_id"),
    )

    budget_account_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("budget_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    repair_ticket_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="CASCADE"),
        nullable=False,
    )
    cost_estimate_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cost_estimates.id", ondelete="SET NULL"),
        nullable=True,
    )
    approved_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    approval_status: Mapped[ApprovalStatus] = mapped_column(
        SqlEnum(ApprovalStatus, name="approval_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
    )
    committed_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    approved_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    committed_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    approved_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    budget_account: Mapped[BudgetAccount] = relationship(back_populates="commitments")


class TicketApproval(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "ticket_approvals"
    __table_args__ = (
        Index("ix_ticket_approvals_repair_ticket_id", "repair_ticket_id"),
        Index("ix_ticket_approvals_approval_status", "approval_status"),
    )

    repair_ticket_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="CASCADE"),
        nullable=False,
    )
    requested_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    approver_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    approval_status: Mapped[ApprovalStatus] = mapped_column(
        SqlEnum(ApprovalStatus, name="approval_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
    )
    requested_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    decided_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decision_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    repair_ticket: Mapped[RepairTicket] = relationship(back_populates="approvals")


class TicketAssignment(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "ticket_assignments"
    __table_args__ = (
        UniqueConstraint("repair_ticket_id", "engineer_user_id", name="uq_ticket_assignments_ticket_engineer"),
        Index("ix_ticket_assignments_engineer_user_id", "engineer_user_id"),
        Index("ix_ticket_assignments_assignment_status", "assignment_status"),
    )

    repair_ticket_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="CASCADE"),
        nullable=False,
    )
    engineer_user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    assigned_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    assignment_status: Mapped[AssignmentStatus] = mapped_column(
        SqlEnum(AssignmentStatus, name="assignment_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
    )
    assigned_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    accepted_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    route_sequence: Mapped[int | None] = mapped_column(Integer, nullable=True)
    dispatch_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    repair_ticket: Mapped[RepairTicket] = relationship(back_populates="assignments")


class RepairAction(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "repair_actions"
    __table_args__ = (
        CheckConstraint("quantity >= 0", name="repair_actions_quantity_nonnegative"),
        CheckConstraint("unit_cost >= 0", name="repair_actions_unit_cost_nonnegative"),
        CheckConstraint("estimated_cost >= 0", name="repair_actions_estimated_cost_nonnegative"),
        Index("ix_repair_actions_repair_ticket_id", "repair_ticket_id"),
    )

    repair_ticket_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="CASCADE"),
        nullable=False,
    )
    hazard_category_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    action_code: Mapped[str] = mapped_column(String(50), nullable=False)
    action_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    unit_of_measure: Mapped[str | None] = mapped_column(String(50), nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default=text("0"))
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    estimated_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    actual_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    status: Mapped[RepairActionStatus] = mapped_column(
        SqlEnum(RepairActionStatus, name="repair_action_status_enum"),
        nullable=False,
        server_default=text("'planned'"),
    )
    completed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    repair_ticket: Mapped[RepairTicket] = relationship(back_populates="actions")


class RepairClosureEvidence(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "repair_closure_evidence"
    __table_args__ = (
        CheckConstraint(
            "residual_hazard_score IS NULL OR (residual_hazard_score >= 0 AND residual_hazard_score <= 1)",
            name="repair_closure_evidence_residual_hazard_range",
        ),
        Index("ix_repair_closure_evidence_repair_ticket_id", "repair_ticket_id"),
    )

    repair_ticket_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="CASCADE"),
        nullable=False,
    )
    submitted_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    qa_reviewer_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    evidence_type: Mapped[EvidenceType] = mapped_column(
        SqlEnum(EvidenceType, name="evidence_type_enum"),
        nullable=False,
    )
    qa_status: Mapped[ApprovalStatus] = mapped_column(
        SqlEnum(ApprovalStatus, name="approval_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    residual_hazard_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    submitted_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    reviewed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    repair_ticket: Mapped[RepairTicket] = relationship(back_populates="closure_evidence")
    media_assets: Mapped[List[MediaAsset]] = relationship(back_populates="closure_evidence")


class TicketStatusHistory(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "ticket_status_history"
    __table_args__ = (
        Index("ix_ticket_status_history_repair_ticket_id", "repair_ticket_id"),
        Index("ix_ticket_status_history_changed_at", "changed_at"),
    )

    repair_ticket_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="CASCADE"),
        nullable=False,
    )
    from_status: Mapped[TicketStatus | None] = mapped_column(
        SqlEnum(TicketStatus, name="ticket_status_enum"),
        nullable=True,
    )
    to_status: Mapped[TicketStatus] = mapped_column(
        SqlEnum(TicketStatus, name="ticket_status_enum"),
        nullable=False,
    )
    changed_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    changed_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    repair_ticket: Mapped[RepairTicket] = relationship(back_populates="status_history")


class Notification(UUIDPrimaryKeyMixin, TimestampAuditMixin, Base):
    __tablename__ = "notifications"
    __table_args__ = (
        Index("ix_notifications_status_scheduled_at", "status", "scheduled_at"),
        Index("ix_notifications_user_id", "user_id"),
        Index("ix_notifications_ticket_id", "repair_ticket_id"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    complaint_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("complaints.id", ondelete="SET NULL"),
        nullable=True,
    )
    repair_ticket_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repair_tickets.id", ondelete="SET NULL"),
        nullable=True,
    )
    channel: Mapped[NotificationChannel] = mapped_column(
        SqlEnum(NotificationChannel, name="notification_channel_enum"),
        nullable=False,
    )
    status: Mapped[NotificationStatus] = mapped_column(
        SqlEnum(NotificationStatus, name="notification_status_enum"),
        nullable=False,
        server_default=text("'queued'"),
    )
    template_key: Mapped[str | None] = mapped_column(String(100), nullable=True)
    subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    body_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    body_html: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    scheduled_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    sent_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    read_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    external_message_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    failure_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    organization: Mapped[Organization] = relationship(back_populates="notifications")
    repair_ticket: Mapped[RepairTicket | None] = relationship(back_populates="notifications")
    deliveries: Mapped[List[NotificationDelivery]] = relationship(back_populates="notification")


class NotificationDelivery(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "notification_deliveries"
    __table_args__ = (
        UniqueConstraint("notification_id", "attempt_number", name="uq_notification_deliveries_notification_attempt"),
        Index("ix_notification_deliveries_status", "status"),
    )

    notification_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("notifications.id", ondelete="CASCADE"),
        nullable=False,
    )
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    provider_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    provider_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[NotificationStatus] = mapped_column(
        SqlEnum(NotificationStatus, name="notification_status_enum"),
        nullable=False,
    )
    attempted_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    response_payload: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    notification: Mapped[Notification] = relationship(back_populates="deliveries")


class AnalyticsDailyMetric(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "analytics_daily_metrics"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "metric_date",
            "ward_id",
            "category_id",
            name="uq_analytics_daily_metrics_scope",
        ),
        Index("ix_analytics_daily_metrics_metric_date", "metric_date"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    ward_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("wards.id", ondelete="SET NULL"),
        nullable=True,
    )
    category_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    metric_date: Mapped[Date] = mapped_column(Date, nullable=False)
    complaints_received: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    hazards_confirmed: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    tickets_created: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    tickets_closed: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    average_resolution_hours: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    total_estimated_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    total_actual_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default=text("0"))
    emergency_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))


class AnalyticsHazardHotspot(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "analytics_hazard_hotspots"
    __table_args__ = (
        Index("ix_analytics_hazard_hotspots_hotspot_date", "hotspot_date"),
        Index("ix_analytics_hazard_hotspots_centroid_gist", "centroid", postgresql_using="gist"),
    )

    organization_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    ward_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("wards.id", ondelete="SET NULL"),
        nullable=True,
    )
    category_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hazard_categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    hotspot_date: Mapped[Date] = mapped_column(Date, nullable=False)
    centroid: Mapped[object] = mapped_column(Geography("POINT", srid=4326), nullable=False)
    radius_meters: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    hazard_count: Mapped[int] = mapped_column(Integer, nullable=False)
    open_ticket_count: Mapped[int] = mapped_column(Integer, nullable=False)
    severity_index: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    hotspot_score: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)


class AuditEvent(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "audit_events"
    __table_args__ = (
        Index("ix_audit_events_organization_id", "organization_id"),
        Index("ix_audit_events_resource_type_resource_id", "resource_type", "resource_id"),
        Index("ix_audit_events_occurred_at", "occurred_at"),
    )

    organization_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        nullable=True,
    )
    actor_type: Mapped[AuditActorType] = mapped_column(
        SqlEnum(AuditActorType, name="audit_actor_type_enum"),
        nullable=False,
    )
    actor_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    actor_agent_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(100), nullable=False)
    before_state: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    after_state: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    correlation_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    occurred_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )


class AgentTrace(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "agent_traces"
    __table_args__ = (
        Index("ix_agent_traces_workflow_run_id", "workflow_run_id"),
        Index("ix_agent_traces_agent_name", "agent_name"),
        Index("ix_agent_traces_started_at", "started_at"),
    )

    organization_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        nullable=True,
    )
    initiated_by_user_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    workflow_run_id: Mapped[str] = mapped_column(String(100), nullable=False)
    agent_name: Mapped[str] = mapped_column(String(100), nullable=False)
    tool_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source_resource_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source_resource_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    decision_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    input_payload: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    output_payload: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    started_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    completed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
