# RoadGuardian AI Database Design

## 1. ER Diagram

```mermaid
erDiagram
    organizations ||--o{ departments : has
    organizations ||--o{ wards : governs
    organizations ||--o{ users : owns
    organizations ||--o{ complaints : receives
    organizations ||--o{ hazard_cases : manages
    organizations ||--o{ fiscal_years : defines
    organizations ||--o{ notifications : sends
    organizations ||--o{ analytics_daily_metrics : aggregates
    organizations ||--o{ analytics_hazard_hotspots : maps

    departments ||--o{ users : contains
    departments ||--o{ repair_tickets : handles
    departments ||--o{ budget_accounts : owns

    wards ||--o{ users : scoped_to
    wards ||--o{ complaints : located_in
    wards ||--o{ hazard_cases : located_in
    wards ||--o{ budget_allocations : targeted_to
    wards ||--o{ analytics_daily_metrics : summarized_for
    wards ||--o{ analytics_hazard_hotspots : clustered_for

    users ||--o{ user_roles : assigned
    roles ||--o{ user_roles : granted
    users ||--|| engineer_profiles : extends
    organizations ||--o{ engineer_profiles : contracts

    users ||--o{ complaints : submits
    complaints ||--o{ complaint_status_history : tracks
    complaints ||--o{ media_assets : includes
    complaints ||--o{ hazard_detections : produces
    complaints ||--o{ hazard_case_complaints : links
    complaints ||--o{ repair_tickets : spawns

    hazard_categories ||--o{ hazard_detections : classifies
    hazard_categories ||--o{ hazard_cases : categorizes
    hazard_categories ||--o{ budget_allocations : funds
    hazard_categories ||--o{ repair_actions : templates
    hazard_categories ||--o{ analytics_daily_metrics : groups
    hazard_categories ||--o{ analytics_hazard_hotspots : groups

    media_assets ||--o{ hazard_detections : source_for
    hazard_cases ||--o{ hazard_case_complaints : groups
    hazard_cases ||--o{ hazard_case_detections : aggregates
    hazard_detections ||--o{ hazard_case_detections : attached_to
    hazard_cases ||--o{ priority_scores : scored_by
    hazard_cases ||--o{ cost_estimates : estimated_for
    hazard_cases ||--o{ repair_tickets : resolved_by

    fiscal_years ||--o{ budget_accounts : contains
    budget_accounts ||--o{ budget_allocations : allocates
    budget_accounts ||--o{ budget_commitments : commits
    repair_tickets ||--o{ budget_commitments : consumes
    cost_estimates ||--o{ budget_commitments : justifies

    repair_tickets ||--o{ ticket_approvals : approved_by
    repair_tickets ||--o{ ticket_assignments : assigned_to
    repair_tickets ||--o{ repair_actions : composed_of
    repair_tickets ||--o{ repair_closure_evidence : verified_by
    repair_tickets ||--o{ ticket_status_history : transitions
    repair_tickets ||--o{ notifications : notifies

    repair_closure_evidence ||--o{ media_assets : stores
    notifications ||--o{ notification_deliveries : delivered_as

    organizations ||--o{ audit_events : audits
    organizations ||--o{ agent_traces : traces
```

## 2. Database Schema

The operational database uses PostgreSQL 16+ with PostGIS and `pgcrypto`.

- Logical schema: `public`
- Extensions:
  - `postgis`
  - `pgcrypto`
- ID standard: UUIDv4 generated in PostgreSQL via `gen_random_uuid()`
- Spatial standard:
  - `GEOMETRY(MULTIPOLYGON, 4326)` for ward boundaries
  - `GEOGRAPHY(POINT, 4326)` for complaint and hazard coordinates

### Domain Table Groups

- Identity and org: `organizations`, `departments`, `wards`, `users`, `roles`, `user_roles`, `engineer_profiles`
- Complaint intake: `complaints`, `complaint_status_history`, `media_assets`
- Hazard intelligence: `hazard_categories`, `hazard_detections`, `hazard_cases`, `hazard_case_complaints`, `hazard_case_detections`, `priority_scores`, `cost_estimates`
- Budgeting: `fiscal_years`, `budget_accounts`, `budget_allocations`, `budget_commitments`
- Ticketing and closure: `repair_tickets`, `ticket_approvals`, `ticket_assignments`, `repair_actions`, `repair_closure_evidence`, `ticket_status_history`
- Communication and governance: `notifications`, `notification_deliveries`, `audit_events`, `agent_traces`
- Analytics: `analytics_daily_metrics`, `analytics_hazard_hotspots`

## 3. SQL Tables

The full DDL snapshot is stored at [backend/database/sql/001_initial_schema.sql](C:/Users/ragul/Pictures/codex%20hackathon/backend/database/sql/001_initial_schema.sql:1).

## 4. Relationships

- One organization has many departments, wards, users, complaints, hazard cases, budgets, tickets, notifications, and analytics records.
- One user can have many roles through `user_roles`.
- One user may have one `engineer_profile`.
- One complaint can have many media assets, status history records, and hazard detections.
- Many complaints can roll up into one hazard case using `hazard_case_complaints`.
- Many hazard detections can roll up into one hazard case using `hazard_case_detections`.
- One hazard case can produce many priority scores, cost estimates, and repair tickets.
- One repair ticket can have many approvals, assignments, repair actions, status history records, and closure evidence rows.
- One notification can have many delivery attempts.

## 5. Primary Keys

- All primary entities use UUID PKs.
- Junction tables use composite PKs where that better expresses uniqueness:
  - `user_roles (user_id, role_id)`
  - `hazard_case_complaints (hazard_case_id, complaint_id)`
  - `hazard_case_detections (hazard_case_id, hazard_detection_id)`

## 6. Foreign Keys

Key FK patterns:

- Org scoping:
  - Most business tables include `organization_id -> organizations.id`
- Ownership and actors:
  - `submitted_by_user_id -> users.id`
  - `engineer_user_id -> users.id`
  - `approved_by_user_id -> users.id`
- Geo ownership:
  - `ward_id -> wards.id`
- Hazard routing:
  - `category_id -> hazard_categories.id`
  - `hazard_case_id -> hazard_cases.id`
  - `hazard_detection_id -> hazard_detections.id`
- Budget routing:
  - `budget_account_id -> budget_accounts.id`
  - `cost_estimate_id -> cost_estimates.id`

## 7. Indexes

### Unique Indexes

- `organizations.code`
- `roles.key`
- `users.email`
- `users.phone`
- `complaints.tracking_code`
- `media_assets.object_key`
- `hazard_categories.code`
- `hazard_cases.canonical_code`
- `repair_tickets.ticket_number`

### Search and Workflow Indexes

- Complaint status and submission timestamps
- Hazard case severity, status, and last detection time
- Ticket status, priority, due date, and department scope
- Notification status and schedule windows

### Geospatial Indexes

- GIST on `wards.boundary`
- GIST on `complaints.location`
- GIST on `hazard_cases.location`
- GIST on `analytics_hazard_hotspots.centroid`

## 8. Constraints

Important constraints enforced:

- Budget amounts, costs, and quantities must be non-negative
- Hazard confidence must stay between `0` and `1`
- Priority score must stay between `0` and `100`
- Complaint contactability requires at least one of `email` or `phone` when a citizen identity is absent
- Fiscal year end date must be greater than start date
- Budget allocation end date must be greater than or equal to start date
- Closure residual hazard score must stay between `0` and `1`
- Ticket dates maintain chronological integrity via application and status-transition rules

## 9. UUID Strategy

- UUID primary keys are generated in the database with `gen_random_uuid()`
- This avoids central sequence contention in distributed microservices
- Client-side IDs are not trusted as authoritative identifiers
- Cross-service references remain globally unique and safe for async workflows

## 10. Soft Delete Strategy

Soft delete is implemented on mutable business tables with:

- `is_deleted BOOLEAN NOT NULL DEFAULT FALSE`
- `deleted_at TIMESTAMPTZ NULL`
- `deleted_by_user_id UUID NULL`

Append-only history, audit, notification delivery, and analytics tables are not soft-deleted. They are retained for accountability and reporting.

## 11. Audit Fields

Mutable business entities include:

- `created_at`
- `updated_at`
- `created_by_user_id`
- `updated_by_user_id`
- `row_version`

Operational governance tables also include:

- `occurred_at` for audits
- `started_at` and `completed_at` for agent traces

## 12. Complaint Tables

- `complaints`
- `complaint_status_history`
- `media_assets`

These cover citizen submissions, media intake, location details, and moderation history.

## 13. Hazard Tables

- `hazard_categories`
- `hazard_detections`
- `hazard_cases`
- `hazard_case_complaints`
- `hazard_case_detections`
- `priority_scores`
- `cost_estimates`

These support raw model outputs, de-duplicated municipal issues, prioritization, and repair estimation.

## 14. User Tables

- `users`
- `roles`
- `user_roles`
- `organizations`
- `departments`
- `wards`

These support RBAC, district scoping, and multi-tenant municipal operations.

## 15. Engineer Tables

- `engineer_profiles`
- `ticket_assignments`
- `repair_closure_evidence`

These support field staff attributes, dispatch, and closure verification.

## 16. Municipal Budget Tables

- `fiscal_years`
- `budget_accounts`
- `budget_allocations`
- `budget_commitments`

These support district-level allocation, hazard-category targeting, and ticket-level budget commitment tracking.

## 17. Repair Ticket Tables

- `repair_tickets`
- `ticket_approvals`
- `ticket_assignments`
- `repair_actions`
- `repair_closure_evidence`
- `ticket_status_history`

These support the full work-order lifecycle from creation through QA closure.

## 18. Notification Tables

- `notifications`
- `notification_deliveries`

These support omnichannel delivery, provider retries, delivery traces, and citizen-facing status updates.

## 19. Analytics Tables

- `analytics_daily_metrics`
- `analytics_hazard_hotspots`

These provide operational reporting snapshots while the long-horizon warehouse can be built separately.

## 20. Alembic Migrations

Alembic assets are included here:

- Config: [backend/database/alembic.ini](C:/Users/ragul/Pictures/codex%20hackathon/backend/database/alembic.ini:1)
- Environment: [backend/database/migrations/env.py](C:/Users/ragul/Pictures/codex%20hackathon/backend/database/migrations/env.py:1)
- Initial migration: [backend/database/migrations/versions/20260803_0001_initial_schema.py](C:/Users/ragul/Pictures/codex%20hackathon/backend/database/migrations/versions/20260803_0001_initial_schema.py:1)

## Relationship Summary

### Highest-Value Operational Paths

- `complaints -> hazard_detections -> hazard_cases -> repair_tickets`
- `repair_tickets -> budget_commitments -> budget_accounts -> fiscal_years`
- `repair_tickets -> ticket_assignments -> engineer_profiles`
- `complaints / repair_tickets -> notifications -> notification_deliveries`

### Design Notes

- History and analytics tables are append-only by design.
- Hazard cases are the canonical municipal issue unit; complaints and detections are evidence.
- Tickets are operational work orders and may be regenerated or reopened without losing upstream complaint history.
- Budget commitments are separated from cost estimates so finance can approve, partially approve, or reject estimates without mutating the original model output.
