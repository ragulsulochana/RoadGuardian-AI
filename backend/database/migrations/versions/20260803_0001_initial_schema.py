"""Initial RoadGuardian AI PostgreSQL/PostGIS schema.

Revision ID: 20260803_0001
Revises: None
Create Date: 2026-08-03 16:55:00
"""

from alembic import op


revision = "20260803_0001"
down_revision = None
branch_labels = None
depends_on = None


UPGRADE_SQL = """
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS postgis;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'organization_type_enum') THEN
        CREATE TYPE organization_type_enum AS ENUM ('municipality', 'contractor', 'utility', 'department');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'organization_status_enum') THEN
        CREATE TYPE organization_status_enum AS ENUM ('active', 'inactive', 'suspended');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'user_type_enum') THEN
        CREATE TYPE user_type_enum AS ENUM ('citizen', 'engineer', 'supervisor', 'admin', 'contractor', 'system_agent');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'user_status_enum') THEN
        CREATE TYPE user_status_enum AS ENUM ('invited', 'active', 'suspended', 'disabled');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'verification_status_enum') THEN
        CREATE TYPE verification_status_enum AS ENUM ('unverified', 'pending', 'verified', 'rejected');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'report_source_enum') THEN
        CREATE TYPE report_source_enum AS ENUM ('citizen_portal', 'mobile_app', 'drone', 'fixed_camera', 'municipal_vehicle', 'call_center', 'api');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'complaint_status_enum') THEN
        CREATE TYPE complaint_status_enum AS ENUM ('submitted', 'under_review', 'merged', 'converted_to_ticket', 'rejected', 'closed');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'media_type_enum') THEN
        CREATE TYPE media_type_enum AS ENUM ('image', 'video');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'media_status_enum') THEN
        CREATE TYPE media_status_enum AS ENUM ('uploaded', 'processing', 'analyzed', 'failed', 'archived');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'hazard_severity_enum') THEN
        CREATE TYPE hazard_severity_enum AS ENUM ('low', 'medium', 'high', 'critical');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'hazard_status_enum') THEN
        CREATE TYPE hazard_status_enum AS ENUM ('detected', 'pending_review', 'confirmed', 'rejected', 'merged', 'ticketed', 'resolved');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'priority_level_enum') THEN
        CREATE TYPE priority_level_enum AS ENUM ('low', 'medium', 'high', 'urgent', 'emergency');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'ticket_status_enum') THEN
        CREATE TYPE ticket_status_enum AS ENUM ('draft', 'open', 'approved', 'assigned', 'en_route', 'in_progress', 'blocked', 'completed', 'closed', 'cancelled', 'reopened');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'assignment_status_enum') THEN
        CREATE TYPE assignment_status_enum AS ENUM ('pending', 'accepted', 'rejected', 'en_route', 'on_site', 'completed', 'cancelled');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'notification_channel_enum') THEN
        CREATE TYPE notification_channel_enum AS ENUM ('email', 'sms', 'whatsapp', 'push', 'webhook', 'in_app');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'notification_status_enum') THEN
        CREATE TYPE notification_status_enum AS ENUM ('queued', 'sent', 'delivered', 'failed', 'read');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'budget_status_enum') THEN
        CREATE TYPE budget_status_enum AS ENUM ('draft', 'approved', 'active', 'exhausted', 'closed');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'approval_status_enum') THEN
        CREATE TYPE approval_status_enum AS ENUM ('pending', 'approved', 'rejected', 'auto_approved');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'evidence_type_enum') THEN
        CREATE TYPE evidence_type_enum AS ENUM ('before_repair', 'during_repair', 'after_repair', 'qa_reinspection');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'audit_actor_type_enum') THEN
        CREATE TYPE audit_actor_type_enum AS ENUM ('user', 'agent', 'system');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'cost_estimate_status_enum') THEN
        CREATE TYPE cost_estimate_status_enum AS ENUM ('draft', 'proposed', 'approved', 'superseded');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'repair_action_status_enum') THEN
        CREATE TYPE repair_action_status_enum AS ENUM ('planned', 'approved', 'completed', 'cancelled');
    END IF;
END$$;

CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) NOT NULL UNIQUE,
    org_type organization_type_enum NOT NULL,
    status organization_status_enum NOT NULL DEFAULT 'active',
    contact_email VARCHAR(255),
    contact_phone VARCHAR(30),
    settings JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID
);

CREATE TABLE departments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT uq_departments_org_code UNIQUE (organization_id, code)
);

CREATE TABLE wards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) NOT NULL,
    boundary geometry(MULTIPOLYGON, 4326),
    centroid geography(POINT, 4326),
    road_length_km NUMERIC(10, 2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT uq_wards_org_code UNIQUE (organization_id, code)
);

CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    key VARCHAR(100) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    is_system BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    department_id UUID REFERENCES departments(id) ON DELETE SET NULL,
    ward_id UUID REFERENCES wards(id) ON DELETE SET NULL,
    external_auth_subject VARCHAR(255) UNIQUE,
    user_type user_type_enum NOT NULL,
    status user_status_enum NOT NULL DEFAULT 'active',
    verification_status verification_status_enum NOT NULL DEFAULT 'unverified',
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(30),
    password_hash VARCHAR(255),
    language_code VARCHAR(10) NOT NULL DEFAULT 'en',
    last_login_at TIMESTAMPTZ,
    preferences JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT uq_users_email UNIQUE (email),
    CONSTRAINT uq_users_phone UNIQUE (phone),
    CONSTRAINT ck_users_contact_required CHECK ((email IS NOT NULL AND email <> '') OR (phone IS NOT NULL AND phone <> ''))
);

CREATE TABLE engineer_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    contractor_organization_id UUID REFERENCES organizations(id) ON DELETE SET NULL,
    supervisor_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    employee_code VARCHAR(50) NOT NULL UNIQUE,
    license_number VARCHAR(100),
    skill_tags VARCHAR(50)[] NOT NULL DEFAULT '{}'::varchar[],
    max_concurrent_tickets INTEGER NOT NULL DEFAULT 5,
    is_field_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT uq_engineer_profiles_user_id UNIQUE (user_id)
);

CREATE TABLE complaints (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    submitted_by_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    ward_id UUID REFERENCES wards(id) ON DELETE SET NULL,
    duplicate_of_complaint_id UUID REFERENCES complaints(id) ON DELETE SET NULL,
    tracking_code VARCHAR(50) NOT NULL UNIQUE,
    source report_source_enum NOT NULL,
    status complaint_status_enum NOT NULL DEFAULT 'submitted',
    title VARCHAR(255),
    description TEXT,
    language_code VARCHAR(10) NOT NULL DEFAULT 'en',
    occurred_at TIMESTAMPTZ,
    reported_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    contact_name VARCHAR(255),
    contact_email VARCHAR(255),
    contact_phone VARCHAR(30),
    address_text TEXT,
    location geography(POINT, 4326),
    location_accuracy_meters NUMERIC(10, 2),
    ai_summary TEXT,
    is_public BOOLEAN NOT NULL DEFAULT TRUE,
    review_notes TEXT,
    attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT ck_complaints_contact_or_user_required CHECK (
        submitted_by_user_id IS NOT NULL OR contact_email IS NOT NULL OR contact_phone IS NOT NULL
    )
);

CREATE TABLE complaint_status_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    complaint_id UUID NOT NULL REFERENCES complaints(id) ON DELETE CASCADE,
    from_status complaint_status_enum,
    to_status complaint_status_enum NOT NULL,
    changed_by_user_id UUID,
    reason TEXT,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE hazard_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    default_priority priority_level_enum NOT NULL DEFAULT 'medium',
    standard_unit VARCHAR(50),
    default_unit_cost NUMERIC(14, 2),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID
);

CREATE TABLE hazard_cases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    category_id UUID NOT NULL REFERENCES hazard_categories(id) ON DELETE RESTRICT,
    ward_id UUID REFERENCES wards(id) ON DELETE SET NULL,
    primary_complaint_id UUID REFERENCES complaints(id) ON DELETE SET NULL,
    duplicate_of_case_id UUID REFERENCES hazard_cases(id) ON DELETE SET NULL,
    canonical_code VARCHAR(50) NOT NULL UNIQUE,
    severity hazard_severity_enum NOT NULL,
    status hazard_status_enum NOT NULL DEFAULT 'detected',
    description TEXT,
    location geography(POINT, 4326),
    address_text TEXT,
    road_name VARCHAR(255),
    lane_direction VARCHAR(100),
    first_detected_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_detected_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    confirmed_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ,
    resolution_notes TEXT,
    ai_risk_summary TEXT,
    attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID
);

CREATE TABLE repair_tickets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    hazard_case_id UUID NOT NULL REFERENCES hazard_cases(id) ON DELETE RESTRICT,
    department_id UUID REFERENCES departments(id) ON DELETE SET NULL,
    budget_account_id UUID,
    created_from_complaint_id UUID REFERENCES complaints(id) ON DELETE SET NULL,
    approved_by_user_id UUID,
    ticket_number VARCHAR(50) NOT NULL UNIQUE,
    ticket_status ticket_status_enum NOT NULL DEFAULT 'draft',
    priority_level priority_level_enum NOT NULL DEFAULT 'medium',
    approval_status approval_status_enum NOT NULL DEFAULT 'pending',
    title VARCHAR(255) NOT NULL,
    description TEXT,
    instructions TEXT,
    assigned_team_name VARCHAR(255),
    due_at TIMESTAMPTZ,
    scheduled_start_at TIMESTAMPTZ,
    scheduled_end_at TIMESTAMPTZ,
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    closed_at TIMESTAMPTZ,
    blocked_reason TEXT,
    reopened_count INTEGER NOT NULL DEFAULT 0,
    actual_cost NUMERIC(14, 2),
    currency_code VARCHAR(3) NOT NULL DEFAULT 'USD',
    closure_summary TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID
);

CREATE TABLE media_assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    complaint_id UUID REFERENCES complaints(id) ON DELETE CASCADE,
    hazard_case_id UUID REFERENCES hazard_cases(id) ON DELETE SET NULL,
    ticket_id UUID REFERENCES repair_tickets(id) ON DELETE SET NULL,
    closure_evidence_id UUID,
    uploaded_by_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    media_type media_type_enum NOT NULL,
    status media_status_enum NOT NULL DEFAULT 'uploaded',
    object_key VARCHAR(512) NOT NULL UNIQUE,
    thumbnail_object_key VARCHAR(512),
    storage_bucket VARCHAR(255) NOT NULL,
    checksum_sha256 VARCHAR(64),
    mime_type VARCHAR(255),
    file_size_bytes BIGINT,
    width_px INTEGER,
    height_px INTEGER,
    duration_seconds NUMERIC(10, 2),
    captured_at TIMESTAMPTZ,
    attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID
);

CREATE TABLE hazard_detections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    complaint_id UUID NOT NULL REFERENCES complaints(id) ON DELETE CASCADE,
    media_asset_id UUID NOT NULL REFERENCES media_assets(id) ON DELETE CASCADE,
    category_id UUID NOT NULL REFERENCES hazard_categories(id) ON DELETE RESTRICT,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(100) NOT NULL,
    confidence NUMERIC(5, 4) NOT NULL,
    bbox_xmin NUMERIC(10, 4),
    bbox_ymin NUMERIC(10, 4),
    bbox_xmax NUMERIC(10, 4),
    bbox_ymax NUMERIC(10, 4),
    segmentation_area_sq_meters NUMERIC(12, 4),
    estimated_depth_cm NUMERIC(10, 2),
    frame_timestamp_seconds NUMERIC(10, 2),
    detected_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    raw_output JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT ck_hazard_detections_confidence_range CHECK (confidence >= 0 AND confidence <= 1)
);

CREATE TABLE hazard_case_complaints (
    hazard_case_id UUID NOT NULL REFERENCES hazard_cases(id) ON DELETE CASCADE,
    complaint_id UUID NOT NULL REFERENCES complaints(id) ON DELETE CASCADE,
    linked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    link_type VARCHAR(50) NOT NULL DEFAULT 'evidence',
    PRIMARY KEY (hazard_case_id, complaint_id)
);

CREATE TABLE hazard_case_detections (
    hazard_case_id UUID NOT NULL REFERENCES hazard_cases(id) ON DELETE CASCADE,
    hazard_detection_id UUID NOT NULL REFERENCES hazard_detections(id) ON DELETE CASCADE,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    linked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (hazard_case_id, hazard_detection_id)
);

CREATE TABLE priority_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    hazard_case_id UUID NOT NULL REFERENCES hazard_cases(id) ON DELETE CASCADE,
    priority_level priority_level_enum NOT NULL,
    total_score NUMERIC(5, 2) NOT NULL,
    severity_score NUMERIC(5, 2) NOT NULL,
    traffic_score NUMERIC(5, 2) NOT NULL,
    proximity_score NUMERIC(5, 2) NOT NULL,
    recurrence_score NUMERIC(5, 2) NOT NULL,
    weather_score NUMERIC(5, 2) NOT NULL,
    sla_deadline_at TIMESTAMPTZ,
    recommended_response_minutes INTEGER,
    scoring_version VARCHAR(100) NOT NULL,
    justification TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT ck_priority_scores_total_score_range CHECK (total_score >= 0 AND total_score <= 100)
);

CREATE TABLE cost_estimates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    hazard_case_id UUID NOT NULL REFERENCES hazard_cases(id) ON DELETE CASCADE,
    repair_ticket_id UUID REFERENCES repair_tickets(id) ON DELETE SET NULL,
    estimate_status cost_estimate_status_enum NOT NULL DEFAULT 'draft',
    currency_code VARCHAR(3) NOT NULL DEFAULT 'USD',
    labor_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    material_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    equipment_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    traffic_control_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    contingency_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    total_cost NUMERIC(14, 2) NOT NULL,
    estimated_duration_hours NUMERIC(10, 2),
    confidence_score NUMERIC(5, 4) NOT NULL,
    estimation_method VARCHAR(100) NOT NULL,
    rate_card_version VARCHAR(100),
    breakdown JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT ck_cost_estimates_confidence_range CHECK (confidence_score >= 0 AND confidence_score <= 1),
    CONSTRAINT ck_cost_estimates_total_cost_nonnegative CHECK (total_cost >= 0)
);

CREATE TABLE fiscal_years (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    label VARCHAR(30) NOT NULL,
    starts_on DATE NOT NULL,
    ends_on DATE NOT NULL,
    status budget_status_enum NOT NULL DEFAULT 'draft',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT uq_fiscal_years_org_label UNIQUE (organization_id, label),
    CONSTRAINT ck_fiscal_years_date_order CHECK (ends_on > starts_on)
);

CREATE TABLE budget_accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    fiscal_year_id UUID NOT NULL REFERENCES fiscal_years(id) ON DELETE CASCADE,
    department_id UUID REFERENCES departments(id) ON DELETE SET NULL,
    code VARCHAR(50) NOT NULL,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    description TEXT,
    currency_code VARCHAR(3) NOT NULL DEFAULT 'USD',
    annual_budget NUMERIC(14, 2) NOT NULL,
    reserved_amount NUMERIC(14, 2) NOT NULL DEFAULT 0,
    spent_amount NUMERIC(14, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT uq_budget_accounts_org_year_code UNIQUE (organization_id, fiscal_year_id, code),
    CONSTRAINT ck_budget_accounts_annual_budget_nonnegative CHECK (annual_budget >= 0),
    CONSTRAINT ck_budget_accounts_reserved_amount_nonnegative CHECK (reserved_amount >= 0),
    CONSTRAINT ck_budget_accounts_spent_amount_nonnegative CHECK (spent_amount >= 0)
);

ALTER TABLE repair_tickets
    ADD CONSTRAINT fk_repair_tickets_budget_account_id_budget_accounts
    FOREIGN KEY (budget_account_id) REFERENCES budget_accounts(id) ON DELETE SET NULL;

CREATE TABLE budget_allocations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    budget_account_id UUID NOT NULL REFERENCES budget_accounts(id) ON DELETE CASCADE,
    ward_id UUID REFERENCES wards(id) ON DELETE SET NULL,
    hazard_category_id UUID REFERENCES hazard_categories(id) ON DELETE SET NULL,
    allocated_amount NUMERIC(14, 2) NOT NULL,
    used_amount NUMERIC(14, 2) NOT NULL DEFAULT 0,
    start_date DATE NOT NULL,
    end_date DATE,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT ck_budget_allocations_allocated_amount_nonnegative CHECK (allocated_amount >= 0),
    CONSTRAINT ck_budget_allocations_used_amount_nonnegative CHECK (used_amount >= 0),
    CONSTRAINT ck_budget_allocations_date_order CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE TABLE budget_commitments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    budget_account_id UUID NOT NULL REFERENCES budget_accounts(id) ON DELETE CASCADE,
    repair_ticket_id UUID NOT NULL REFERENCES repair_tickets(id) ON DELETE CASCADE,
    cost_estimate_id UUID REFERENCES cost_estimates(id) ON DELETE SET NULL,
    approved_by_user_id UUID,
    approval_status approval_status_enum NOT NULL DEFAULT 'pending',
    committed_amount NUMERIC(14, 2) NOT NULL,
    approved_amount NUMERIC(14, 2),
    committed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    approved_at TIMESTAMPTZ,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMPTZ,
    deleted_by_user_id UUID,
    CONSTRAINT ck_budget_commitments_committed_amount_nonnegative CHECK (committed_amount >= 0),
    CONSTRAINT ck_budget_commitments_approved_amount_nonnegative CHECK (approved_amount IS NULL OR approved_amount >= 0)
);

CREATE TABLE ticket_approvals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    repair_ticket_id UUID NOT NULL REFERENCES repair_tickets(id) ON DELETE CASCADE,
    requested_by_user_id UUID,
    approver_user_id UUID,
    approval_status approval_status_enum NOT NULL DEFAULT 'pending',
    requested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    decided_at TIMESTAMPTZ,
    decision_notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE ticket_assignments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    repair_ticket_id UUID NOT NULL REFERENCES repair_tickets(id) ON DELETE CASCADE,
    engineer_user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    assigned_by_user_id UUID,
    assignment_status assignment_status_enum NOT NULL DEFAULT 'pending',
    assigned_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    accepted_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    route_sequence INTEGER,
    dispatch_notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT uq_ticket_assignments_ticket_engineer UNIQUE (repair_ticket_id, engineer_user_id)
);

CREATE TABLE repair_actions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    repair_ticket_id UUID NOT NULL REFERENCES repair_tickets(id) ON DELETE CASCADE,
    hazard_category_id UUID REFERENCES hazard_categories(id) ON DELETE SET NULL,
    action_code VARCHAR(50) NOT NULL,
    action_name VARCHAR(255) NOT NULL,
    description TEXT,
    unit_of_measure VARCHAR(50),
    quantity NUMERIC(12, 2) NOT NULL DEFAULT 0,
    unit_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    estimated_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    actual_cost NUMERIC(14, 2),
    status repair_action_status_enum NOT NULL DEFAULT 'planned',
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT ck_repair_actions_quantity_nonnegative CHECK (quantity >= 0),
    CONSTRAINT ck_repair_actions_unit_cost_nonnegative CHECK (unit_cost >= 0),
    CONSTRAINT ck_repair_actions_estimated_cost_nonnegative CHECK (estimated_cost >= 0)
);

CREATE TABLE repair_closure_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    repair_ticket_id UUID NOT NULL REFERENCES repair_tickets(id) ON DELETE CASCADE,
    submitted_by_user_id UUID,
    qa_reviewer_user_id UUID,
    evidence_type evidence_type_enum NOT NULL,
    qa_status approval_status_enum NOT NULL DEFAULT 'pending',
    notes TEXT,
    residual_hazard_score NUMERIC(5, 4),
    submitted_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT ck_repair_closure_evidence_residual_hazard_range CHECK (
        residual_hazard_score IS NULL OR (residual_hazard_score >= 0 AND residual_hazard_score <= 1)
    )
);

ALTER TABLE media_assets
    ADD CONSTRAINT fk_media_assets_closure_evidence_id_repair_closure_evidence
    FOREIGN KEY (closure_evidence_id) REFERENCES repair_closure_evidence(id) ON DELETE SET NULL;

CREATE TABLE ticket_status_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    repair_ticket_id UUID NOT NULL REFERENCES repair_tickets(id) ON DELETE CASCADE,
    from_status ticket_status_enum,
    to_status ticket_status_enum NOT NULL,
    changed_by_user_id UUID,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reason TEXT
);

CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    complaint_id UUID REFERENCES complaints(id) ON DELETE SET NULL,
    repair_ticket_id UUID REFERENCES repair_tickets(id) ON DELETE SET NULL,
    channel notification_channel_enum NOT NULL,
    status notification_status_enum NOT NULL DEFAULT 'queued',
    template_key VARCHAR(100),
    subject VARCHAR(255),
    body_text TEXT,
    body_html TEXT,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    scheduled_at TIMESTAMPTZ,
    sent_at TIMESTAMPTZ,
    delivered_at TIMESTAMPTZ,
    read_at TIMESTAMPTZ,
    external_message_id VARCHAR(255),
    failure_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by_user_id UUID,
    updated_by_user_id UUID,
    row_version INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE notification_deliveries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    notification_id UUID NOT NULL REFERENCES notifications(id) ON DELETE CASCADE,
    attempt_number INTEGER NOT NULL,
    provider_name VARCHAR(100),
    provider_reference VARCHAR(255),
    status notification_status_enum NOT NULL,
    attempted_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    response_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT uq_notification_deliveries_notification_attempt UNIQUE (notification_id, attempt_number)
);

CREATE TABLE analytics_daily_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    ward_id UUID REFERENCES wards(id) ON DELETE SET NULL,
    category_id UUID REFERENCES hazard_categories(id) ON DELETE SET NULL,
    metric_date DATE NOT NULL,
    complaints_received INTEGER NOT NULL DEFAULT 0,
    hazards_confirmed INTEGER NOT NULL DEFAULT 0,
    tickets_created INTEGER NOT NULL DEFAULT 0,
    tickets_closed INTEGER NOT NULL DEFAULT 0,
    average_resolution_hours NUMERIC(10, 2),
    total_estimated_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    total_actual_cost NUMERIC(14, 2) NOT NULL DEFAULT 0,
    emergency_count INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT uq_analytics_daily_metrics_scope UNIQUE (organization_id, metric_date, ward_id, category_id)
);

CREATE TABLE analytics_hazard_hotspots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    ward_id UUID REFERENCES wards(id) ON DELETE SET NULL,
    category_id UUID REFERENCES hazard_categories(id) ON DELETE SET NULL,
    hotspot_date DATE NOT NULL,
    centroid geography(POINT, 4326) NOT NULL,
    radius_meters NUMERIC(10, 2) NOT NULL,
    hazard_count INTEGER NOT NULL,
    open_ticket_count INTEGER NOT NULL,
    severity_index NUMERIC(8, 2) NOT NULL,
    hotspot_score NUMERIC(8, 2) NOT NULL
);

CREATE TABLE audit_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id) ON DELETE SET NULL,
    actor_type audit_actor_type_enum NOT NULL,
    actor_user_id UUID,
    actor_agent_name VARCHAR(100),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id VARCHAR(100) NOT NULL,
    before_state JSONB NOT NULL DEFAULT '{}'::jsonb,
    after_state JSONB NOT NULL DEFAULT '{}'::jsonb,
    ip_address VARCHAR(64),
    user_agent TEXT,
    correlation_id VARCHAR(100),
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE agent_traces (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id) ON DELETE SET NULL,
    initiated_by_user_id UUID,
    workflow_run_id VARCHAR(100) NOT NULL,
    agent_name VARCHAR(100) NOT NULL,
    tool_name VARCHAR(100),
    source_resource_type VARCHAR(100),
    source_resource_id VARCHAR(100),
    status VARCHAR(50) NOT NULL,
    latency_ms INTEGER,
    decision_summary TEXT,
    input_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    output_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMPTZ
);

CREATE INDEX ix_departments_organization_id ON departments (organization_id);
CREATE INDEX ix_wards_organization_id ON wards (organization_id);
CREATE INDEX ix_wards_boundary_gist ON wards USING GIST (boundary);
CREATE INDEX ix_users_organization_id ON users (organization_id);
CREATE INDEX ix_users_department_id ON users (department_id);
CREATE INDEX ix_users_ward_id ON users (ward_id);
CREATE INDEX ix_users_user_type_status ON users (user_type, status);
CREATE INDEX ix_user_roles_role_id ON user_roles (role_id);
CREATE INDEX ix_engineer_profiles_contractor_org_id ON engineer_profiles (contractor_organization_id);
CREATE INDEX ix_complaints_organization_id ON complaints (organization_id);
CREATE INDEX ix_complaints_status_reported_at ON complaints (status, reported_at);
CREATE INDEX ix_complaints_location_gist ON complaints USING GIST (location);
CREATE INDEX ix_complaint_status_history_complaint_id ON complaint_status_history (complaint_id);
CREATE INDEX ix_complaint_status_history_changed_at ON complaint_status_history (changed_at);
CREATE INDEX ix_hazard_categories_is_active ON hazard_categories (is_active);
CREATE INDEX ix_hazard_cases_organization_id ON hazard_cases (organization_id);
CREATE INDEX ix_hazard_cases_status_severity ON hazard_cases (status, severity);
CREATE INDEX ix_hazard_cases_location_gist ON hazard_cases USING GIST (location);
CREATE INDEX ix_media_assets_complaint_id ON media_assets (complaint_id);
CREATE INDEX ix_media_assets_ticket_id ON media_assets (ticket_id);
CREATE INDEX ix_media_assets_hazard_case_id ON media_assets (hazard_case_id);
CREATE INDEX ix_hazard_detections_complaint_id ON hazard_detections (complaint_id);
CREATE INDEX ix_hazard_detections_category_id ON hazard_detections (category_id);
CREATE INDEX ix_hazard_detections_media_asset_id ON hazard_detections (media_asset_id);
CREATE INDEX ix_hazard_case_complaints_complaint_id ON hazard_case_complaints (complaint_id);
CREATE INDEX ix_hazard_case_detections_detection_id ON hazard_case_detections (hazard_detection_id);
CREATE INDEX ix_priority_scores_hazard_case_id ON priority_scores (hazard_case_id);
CREATE INDEX ix_priority_scores_priority_level ON priority_scores (priority_level);
CREATE INDEX ix_cost_estimates_hazard_case_id ON cost_estimates (hazard_case_id);
CREATE INDEX ix_cost_estimates_repair_ticket_id ON cost_estimates (repair_ticket_id);
CREATE INDEX ix_fiscal_years_organization_id ON fiscal_years (organization_id);
CREATE INDEX ix_budget_accounts_department_id ON budget_accounts (department_id);
CREATE INDEX ix_budget_allocations_budget_account_id ON budget_allocations (budget_account_id);
CREATE INDEX ix_budget_allocations_ward_id ON budget_allocations (ward_id);
CREATE INDEX ix_budget_commitments_budget_account_id ON budget_commitments (budget_account_id);
CREATE INDEX ix_budget_commitments_repair_ticket_id ON budget_commitments (repair_ticket_id);
CREATE INDEX ix_repair_tickets_hazard_case_id ON repair_tickets (hazard_case_id);
CREATE INDEX ix_repair_tickets_status_priority ON repair_tickets (ticket_status, priority_level);
CREATE INDEX ix_repair_tickets_due_at ON repair_tickets (due_at);
CREATE INDEX ix_ticket_approvals_repair_ticket_id ON ticket_approvals (repair_ticket_id);
CREATE INDEX ix_ticket_approvals_approval_status ON ticket_approvals (approval_status);
CREATE INDEX ix_ticket_assignments_engineer_user_id ON ticket_assignments (engineer_user_id);
CREATE INDEX ix_ticket_assignments_assignment_status ON ticket_assignments (assignment_status);
CREATE INDEX ix_repair_actions_repair_ticket_id ON repair_actions (repair_ticket_id);
CREATE INDEX ix_repair_closure_evidence_repair_ticket_id ON repair_closure_evidence (repair_ticket_id);
CREATE INDEX ix_ticket_status_history_repair_ticket_id ON ticket_status_history (repair_ticket_id);
CREATE INDEX ix_ticket_status_history_changed_at ON ticket_status_history (changed_at);
CREATE INDEX ix_notifications_status_scheduled_at ON notifications (status, scheduled_at);
CREATE INDEX ix_notifications_user_id ON notifications (user_id);
CREATE INDEX ix_notifications_ticket_id ON notifications (repair_ticket_id);
CREATE INDEX ix_notification_deliveries_status ON notification_deliveries (status);
CREATE INDEX ix_analytics_daily_metrics_metric_date ON analytics_daily_metrics (metric_date);
CREATE INDEX ix_analytics_hazard_hotspots_hotspot_date ON analytics_hazard_hotspots (hotspot_date);
CREATE INDEX ix_analytics_hazard_hotspots_centroid_gist ON analytics_hazard_hotspots USING GIST (centroid);
CREATE INDEX ix_audit_events_organization_id ON audit_events (organization_id);
CREATE INDEX ix_audit_events_resource_type_resource_id ON audit_events (resource_type, resource_id);
CREATE INDEX ix_audit_events_occurred_at ON audit_events (occurred_at);
CREATE INDEX ix_agent_traces_workflow_run_id ON agent_traces (workflow_run_id);
CREATE INDEX ix_agent_traces_agent_name ON agent_traces (agent_name);
CREATE INDEX ix_agent_traces_started_at ON agent_traces (started_at);
"""


DOWNGRADE_SQL = """
DROP TABLE IF EXISTS agent_traces;
DROP TABLE IF EXISTS audit_events;
DROP TABLE IF EXISTS analytics_hazard_hotspots;
DROP TABLE IF EXISTS analytics_daily_metrics;
DROP TABLE IF EXISTS notification_deliveries;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS ticket_status_history;
DROP TABLE IF EXISTS media_assets;
DROP TABLE IF EXISTS repair_closure_evidence;
DROP TABLE IF EXISTS repair_actions;
DROP TABLE IF EXISTS ticket_assignments;
DROP TABLE IF EXISTS ticket_approvals;
DROP TABLE IF EXISTS budget_commitments;
DROP TABLE IF EXISTS budget_allocations;
DROP TABLE IF EXISTS budget_accounts;
DROP TABLE IF EXISTS fiscal_years;
DROP TABLE IF EXISTS cost_estimates;
DROP TABLE IF EXISTS priority_scores;
DROP TABLE IF EXISTS hazard_case_detections;
DROP TABLE IF EXISTS hazard_case_complaints;
DROP TABLE IF EXISTS hazard_detections;
DROP TABLE IF EXISTS repair_tickets;
DROP TABLE IF EXISTS hazard_cases;
DROP TABLE IF EXISTS hazard_categories;
DROP TABLE IF EXISTS complaint_status_history;
DROP TABLE IF EXISTS complaints;
DROP TABLE IF EXISTS engineer_profiles;
DROP TABLE IF EXISTS user_roles;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS roles;
DROP TABLE IF EXISTS wards;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS organizations;

DROP TYPE IF EXISTS organization_status_enum;
DROP TYPE IF EXISTS repair_action_status_enum;
DROP TYPE IF EXISTS cost_estimate_status_enum;
DROP TYPE IF EXISTS audit_actor_type_enum;
DROP TYPE IF EXISTS evidence_type_enum;
DROP TYPE IF EXISTS approval_status_enum;
DROP TYPE IF EXISTS budget_status_enum;
DROP TYPE IF EXISTS notification_status_enum;
DROP TYPE IF EXISTS notification_channel_enum;
DROP TYPE IF EXISTS assignment_status_enum;
DROP TYPE IF EXISTS ticket_status_enum;
DROP TYPE IF EXISTS priority_level_enum;
DROP TYPE IF EXISTS hazard_status_enum;
DROP TYPE IF EXISTS hazard_severity_enum;
DROP TYPE IF EXISTS media_status_enum;
DROP TYPE IF EXISTS media_type_enum;
DROP TYPE IF EXISTS complaint_status_enum;
DROP TYPE IF EXISTS report_source_enum;
DROP TYPE IF EXISTS verification_status_enum;
DROP TYPE IF EXISTS user_status_enum;
DROP TYPE IF EXISTS user_type_enum;
DROP TYPE IF EXISTS organization_type_enum;
"""


def upgrade() -> None:
    op.execute(UPGRADE_SQL)


def downgrade() -> None:
    op.execute(DOWNGRADE_SQL)
