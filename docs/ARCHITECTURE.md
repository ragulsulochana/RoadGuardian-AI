# RoadGuardian AI

## Vision Agentic Municipal Infrastructure Intelligence

## 1. Executive Summary

RoadGuardian AI is a production-ready municipal infrastructure intelligence platform that ingests road images and videos from citizens, municipal crews, fixed cameras, drones, and third-party devices; detects hazards using computer vision; geo-locates and de-duplicates issues; estimates repair cost and severity; creates engineering work orders; and orchestrates review, assignment, execution, and closure through a multi-agent workflow.

The system is designed for real municipal operations, not a demo. The architecture emphasizes:

- Reliable asynchronous processing for large media workloads
- Human-in-the-loop governance for public-sector accountability
- Geospatial intelligence for prioritization and dispatch
- Agentic automation with bounded actions and auditability
- Multi-tenant readiness for city departments or multiple municipalities
- Security, observability, and compliance from day one

## 2. Business Objectives

- Detect potholes, cracks, surface rutting, waterlogging, missing manhole covers, faded lane markings, debris, and signage damage
- Process both image and video evidence at scale
- Locate hazards on a map using embedded GPS, EXIF, video metadata, route context, or manual pin confirmation
- Estimate severity, safety risk, repair category, crew requirement, and budget impact
- Automatically create repair tickets and route them to engineering operations
- Prioritize issues using AI plus city policy rules
- Support citizens, municipal admins, field engineers, and supervisors
- Maintain a full audit trail for public accountability

## 3. End-to-End System Architecture

### Core Domains

1. Experience Layer
- Citizen web portal
- Engineer operations portal
- Admin command center
- Mobile-responsive field interface

2. Platform API Layer
- API gateway
- Authentication and authorization
- BFF layer for frontend-specific aggregation

3. Operational Core
- Media ingestion
- Hazard detection
- Geospatial intelligence
- Prioritization and cost estimation
- Ticket lifecycle management
- Notification and communication

4. AI and Agent Layer
- Vision inference services
- LLM-driven agent orchestrator
- Specialized municipal workflow agents
- Guardrails, policy checks, and human approval gates

5. Data Layer
- Transactional operational database
- Geospatial database
- Object storage for media
- Search index
- Cache
- Event bus and job queues
- Analytics warehouse

6. Operations Layer
- Observability
- Security monitoring
- CI/CD
- Infrastructure as code

## 4. High-Level Component Diagram

```mermaid
flowchart LR
    A[Citizen Portal] --> G[API Gateway]
    B[Engineer Portal] --> G
    C[Admin Console] --> G
    D[Mobile Upload Clients] --> G
    E[Drone or Camera Feed] --> G

    G --> AUTH[Auth Service]
    G --> BFF[BFF / Backend API]

    BFF --> CASE[Case Management Service]
    BFF --> TICKET[Ticket Service]
    BFF --> USER[User and Org Service]
    BFF --> GEO[Geospatial Intelligence Service]
    BFF --> COST[Cost Estimation Service]
    BFF --> PRIO[Prioritization Service]
    BFF --> NOTIF[Notification Service]
    BFF --> AGENT[Agent Orchestrator Service]

    G --> INGEST[Media Ingestion Service]
    INGEST --> STORE[(Object Storage)]
    INGEST --> QUEUE[(Event Bus / Queue)]

    QUEUE --> PREP[Media Preprocessing Service]
    PREP --> VISION[Vision Detection Service]
    VISION --> GEO
    VISION --> CASE
    GEO --> PRIO
    COST --> PRIO
    PRIO --> TICKET

    AGENT --> REVIEW[Review Agent]
    AGENT --> TRIAGE[Triage Agent]
    AGENT --> PLANNER[Repair Planning Agent]
    AGENT --> QA[Closure QA Agent]

    CASE --> DB[(PostgreSQL + PostGIS)]
    TICKET --> DB
    USER --> DB
    GEO --> DB
    COST --> DB
    PRIO --> DB
    NOTIF --> DB

    CASE --> SEARCH[(OpenSearch)]
    TICKET --> SEARCH

    DB --> BI[(Analytics Warehouse)]
    STORE --> CDN[CDN]
```

## 5. AI Multi-Agent Architecture

### Agent Design Principles

- Agents are bounded by tools, policies, and role-specific permissions
- Final authority for budget approval, contractor dispatch, and ticket closure can require human approval
- Every tool invocation is logged with actor, prompt, tool input, tool output, and decision trace
- Deterministic services handle hard business rules; agents handle reasoning, summarization, exception handling, and workflow acceleration

### Agent Roles

1. Intake Normalization Agent
- Summarizes incoming reports
- Extracts structured context from citizen descriptions
- Detects duplicates in narrative reports
- Recommends follow-up questions when metadata is missing

2. Hazard Review Agent
- Interprets vision model outputs
- Validates class confidence and suggests manual review where uncertainty is high
- Produces explainable hazard summaries for humans

3. Triage and Prioritization Agent
- Combines severity, traffic exposure, school/hospital proximity, weather, repeated complaints, and SLA policy
- Recommends priority tier and urgency
- Escalates severe safety hazards immediately

4. Repair Planning Agent
- Converts detected hazard into standard municipal repair actions
- Selects crew type, materials, equipment, and estimated effort
- Generates engineering work order drafts

5. Citizen Communication Agent
- Drafts status updates in plain language
- Explains why a ticket was accepted, merged, scheduled, or rejected
- Supports multilingual messaging

6. Supervisor Copilot Agent
- Summarizes daily backlog
- Recommends crew allocation and dispatch sequencing
- Highlights budget and SLA risks

7. Closure QA Agent
- Reviews after-repair images
- Compares pre- and post-repair evidence
- Flags likely incomplete or poor-quality repairs

### Agent Control Plane

- Orchestrator: Temporal workflows or equivalent durable workflow engine
- LLM runtime: OpenAI or equivalent production model endpoint
- Tool adapters:
  - Ticket APIs
  - GIS queries
  - Cost calculator
  - Search
  - Notification APIs
  - Reporting services
- Guardrails:
  - PII redaction
  - Prompt injection protection
  - Tool allowlists
  - Budget action approval policies
  - Confidence thresholds

## 6. User Flow

### Citizen Flow

1. Citizen signs in or submits a public report with OTP verification
2. Citizen uploads image or video and optional description
3. System extracts metadata and requests location confirmation if GPS is weak
4. Vision service detects hazards and proposes category
5. System checks for duplicate nearby issues
6. Citizen sees report acknowledgement, tracking ID, and current status
7. Citizen receives notifications as ticket moves through review, assignment, repair, and closure

### Engineer Flow

1. Engineer logs into field portal
2. Engineer views assigned tickets on map and route list
3. Engineer opens ticket with hazard type, severity, repair instructions, and evidence
4. Engineer updates work status: accepted, en route, in progress, blocked, completed
5. Engineer uploads repair proof and notes actual materials used
6. Closure QA checks evidence and either closes or reopens the ticket

### Admin Flow

1. Admin logs into command center
2. Admin reviews live city map, backlog, SLA breaches, and hotspots
3. Admin approves high-cost tickets, bulk assignments, and escalation actions
4. Admin tunes prioritization policies, hazard taxonomies, and cost tables
5. Admin monitors model performance, agent actions, and audit logs
6. Admin exports compliance and city council reports

### Supervisor Flow

1. Supervisor reviews triaged queue and crew capacity
2. Supervisor accepts or overrides AI-generated priority
3. Supervisor dispatches tickets to internal crews or contractors
4. Supervisor monitors progress and overdue work
5. Supervisor validates completion metrics and district performance

## 7. Sequence Diagrams

### Citizen Report to Ticket Creation

```mermaid
sequenceDiagram
    participant Citizen
    participant Portal
    participant API
    participant Ingestion
    participant Queue
    participant Vision
    participant Geo
    participant Triage
    participant Ticket
    participant Notify

    Citizen->>Portal: Upload image/video + description + location
    Portal->>API: Submit report
    API->>Ingestion: Create media intake
    Ingestion->>Queue: Publish media_processing_requested
    Queue->>Vision: Run hazard detection
    Vision->>Geo: Resolve geo point and road segment
    Vision->>Triage: Send detections and confidence
    Geo->>Triage: Send geospatial risk context
    Triage->>Ticket: Create or merge municipal ticket
    Ticket->>Notify: Trigger acknowledgement
    Notify->>Citizen: Send tracking update
```

### Admin Review and Dispatch

```mermaid
sequenceDiagram
    participant Admin
    participant Portal
    participant API
    participant Agent
    participant Ticket
    participant Cost
    participant Dispatch
    participant Engineer

    Admin->>Portal: Open priority queue
    Portal->>API: Request backlog summary
    API->>Agent: Ask for dispatch recommendations
    Agent->>Cost: Fetch cost and effort estimates
    Agent->>Ticket: Fetch severity, SLA, and dependency data
    Agent->>API: Return ranked assignment recommendations
    Admin->>Portal: Approve selected actions
    Portal->>API: Confirm dispatch
    API->>Dispatch: Assign crew and due date
    Dispatch->>Engineer: Push field assignment
```

### Repair Closure Validation

```mermaid
sequenceDiagram
    participant Engineer
    participant Portal
    participant API
    participant QAAgent
    participant Vision
    participant Ticket
    participant Citizen

    Engineer->>Portal: Upload post-repair evidence
    Portal->>API: Submit closure package
    API->>QAAgent: Validate closure
    QAAgent->>Vision: Compare before and after evidence
    Vision->>QAAgent: Return residual hazard score
    QAAgent->>Ticket: Close or reopen with reason
    Ticket->>Citizen: Send completion or rework update
```

## 8. Data Flow Diagram

```mermaid
flowchart TD
    U[User Upload] --> A[API Gateway]
    A --> B[Media Ingestion]
    B --> C[(Object Storage)]
    B --> D[(Queue)]
    D --> E[Preprocessing]
    E --> F[Vision Detection]
    F --> G[Hazard Detections]
    G --> H[Geo Resolver]
    G --> I[Duplicate Detection]
    H --> J[Case Assembly]
    I --> J
    J --> K[Cost Estimation]
    J --> L[Prioritization]
    K --> M[Ticket Generation]
    L --> M
    M --> N[(Operational DB)]
    M --> O[Notifications]
    N --> P[Dashboards]
    N --> Q[Analytics Warehouse]
```

## 9. Microservice Architecture

### Edge and Experience Services

- `api-gateway`
  - Single public entry point
  - Rate limiting, JWT verification, request shaping, audit headers

- `web-bff`
  - Frontend-facing aggregation layer
  - Returns view models optimized for citizen, engineer, and admin UIs

### Core Business Services

- `identity-service`
  - Users, roles, departments, contractors, organizations

- `report-service`
  - Citizen submissions and intake lifecycle

- `media-service`
  - Upload sessions, signed URLs, transcoding coordination, metadata extraction

- `hazard-service`
  - Canonical hazard records, classes, confidence, dimensions, review status

- `geo-service`
  - Reverse geocoding, road segment matching, ward/district lookup, hotspot generation

- `dedupe-service`
  - Similarity search by location, time window, visual signatures, and description embeddings

- `cost-service`
  - Repair templates, unit rates, labor rates, cost estimation, confidence intervals

- `priority-service`
  - Risk scoring, SLA policy engine, escalation rules

- `ticket-service`
  - Work orders, statuses, assignments, evidence, approvals

- `dispatch-service`
  - Crew availability, assignment logic, route grouping

- `notification-service`
  - Email, SMS, WhatsApp, push, webhook notifications

- `audit-service`
  - Immutable action logs and administrative event tracking

### AI and Workflow Services

- `vision-inference-service`
  - Object detection, segmentation, classification, depth/size estimation

- `video-analysis-service`
  - Frame extraction, clip scoring, multi-frame aggregation, track association

- `agent-orchestrator-service`
  - Durable AI workflows, tool execution, approval routing, trace logging

- `model-management-service`
  - Model registry, version rollout, shadow evaluation, drift monitoring

### Platform Services

- `search-service`
  - Full-text and faceted search over tickets, reports, and locations

- `analytics-service`
  - KPI materialization, reports, and BI exports

## 10. API Architecture

### API Style

- External APIs: REST with OpenAPI 3.1
- Internal service-to-service APIs: gRPC for low-latency typed contracts where appropriate
- Async integration: Kafka or RabbitMQ events for long-running and fan-out workflows

### Primary API Domains

- `/auth`
- `/users`
- `/reports`
- `/media`
- `/hazards`
- `/locations`
- `/tickets`
- `/assignments`
- `/costs`
- `/priorities`
- `/notifications`
- `/analytics`
- `/admin`
- `/agents`

### Example Core Endpoints

- `POST /v1/reports`
- `POST /v1/media/upload-session`
- `GET /v1/reports/{reportId}`
- `GET /v1/hazards/{hazardId}`
- `POST /v1/tickets`
- `PATCH /v1/tickets/{ticketId}/priority`
- `PATCH /v1/tickets/{ticketId}/assign`
- `POST /v1/tickets/{ticketId}/closure-evidence`
- `POST /v1/agents/dispatch-recommendations`
- `GET /v1/admin/dashboard/overview`

### Event Contracts

- `report.submitted`
- `media.upload.completed`
- `vision.analysis.completed`
- `hazard.detected`
- `hazard.merged`
- `ticket.created`
- `ticket.assigned`
- `ticket.escalated`
- `repair.completed`
- `ticket.closed`

### API Governance

- Versioned APIs with backward compatibility window
- OpenAPI-first design
- Schema validation at gateway and service level
- Idempotency keys for report submission and ticket creation
- Correlation IDs across sync and async paths

## 11. Authentication and Authorization Architecture

### Identity Model

- Citizens
- Engineers
- Supervisors
- Admins
- Contractors
- System agents

### Authentication

- OIDC/OAuth 2.1 with an identity provider such as Auth0, Keycloak, or Azure AD B2C
- Citizens:
  - Email OTP or phone OTP
  - Optional social login if municipality policy allows
- Staff:
  - SSO via Azure AD or enterprise IdP
  - MFA required
- Services:
  - Short-lived service tokens via workload identity

### Authorization

- RBAC for coarse roles
- ABAC for district, department, contract scope, and budget authority
- Fine-grained policy engine using OPA or Cedar

### Security Controls

- Signed upload URLs with short TTL
- Field-level encryption for sensitive PII
- Secrets from vault, never from source control
- Audit logging for every agent and admin action
- WAF, bot protection, DDoS controls

## 12. Data Architecture

### Primary Datastores

- PostgreSQL for transactional records
- PostGIS for spatial indexing, road segment queries, district overlays, and hotspot clustering
- S3-compatible object storage for raw and processed media
- Redis for caching, short-lived sessions, and queue acceleration
- OpenSearch for fast ticket/report search
- Kafka or RabbitMQ for event-driven workflows
- ClickHouse, BigQuery, or Snowflake for analytics depending on cloud strategy

### Key Data Entities

- User
- Organization
- Report
- MediaAsset
- HazardDetection
- HazardCase
- Ticket
- Assignment
- CostEstimate
- PriorityScore
- Notification
- AuditEvent
- AgentTrace
- RepairClosureEvidence

## 13. Deployment Architecture

### Runtime Topology

- Frontend deployed on CDN + edge hosting
- APIs and services deployed on Kubernetes
- GPU node pool for vision inference
- Separate worker pools for CPU-heavy video preprocessing
- Managed database and managed object storage
- Managed Kafka or RabbitMQ cluster
- Private networking for internal services

### Environment Strategy

- `dev`
- `qa`
- `staging`
- `prod`

Each environment has:

- Separate databases and buckets
- Isolated secrets
- Independent queues and search clusters
- Promotion-based CI/CD with approvals for staging and production

### High-Level Deployment Diagram

```mermaid
flowchart TB
    USER[Browsers / Mobile Clients] --> CDN[CDN + WAF]
    CDN --> FE[Frontend App]
    FE --> APIGW[API Gateway]

    APIGW --> KS[Kubernetes Cluster]
    KS --> CORE[Core Services Node Pool]
    KS --> WORKERS[Async Worker Node Pool]
    KS --> GPU[GPU Inference Node Pool]

    CORE --> PG[(Managed PostgreSQL/PostGIS)]
    CORE --> REDIS[(Redis)]
    CORE --> MQ[(Kafka or RabbitMQ)]
    CORE --> OS[(OpenSearch)]
    WORKERS --> OBJ[(Object Storage)]
    GPU --> OBJ
    GPU --> REG[Model Registry]

    CORE --> OBS[Observability Stack]
    WORKERS --> OBS
    GPU --> OBS
```

## 14. Technology Stack and Justification

### Frontend

- Next.js
  - Mature SSR/ISR support, strong ecosystem, fast admin dashboards, and secure server actions where needed
- TypeScript
  - Safer domain modeling and API contract alignment
- Tailwind CSS + component primitives
  - Fast enterprise UI delivery with design-system consistency
- Mapbox GL or Leaflet
  - Rich geospatial UI for hazard mapping and route visualization

### Backend

- Node.js with NestJS
  - Strong modular architecture, DI, OpenAPI support, and team scalability
- TypeScript
  - Shared types across BFF, APIs, and workflow tools
- gRPC
  - Efficient internal contracts for AI and high-throughput services

### AI and ML

- Python + FastAPI
  - Strong ecosystem for CV, inference services, and experiment velocity
- PyTorch
  - Flexible model development and production inference support
- YOLOv8/RT-DETR or equivalent detector
  - Strong real-time object detection performance
- Segmentation model such as YOLO-seg or Mask2Former
  - Useful for pothole area estimation and repair sizing
- OpenCV
  - Video preprocessing, frame extraction, and image transforms
- MLflow or BentoML model registry pattern
  - Versioning, promotion, and rollback discipline

### Workflow and Agents

- Temporal
  - Durable multi-step workflows, retries, timers, and human approval steps
- OpenAI API
  - High-quality reasoning, summarization, and action planning for bounded municipal workflows
- OPA or Cedar
  - Enforce authorization and agent policy constraints

### Data and Infrastructure

- PostgreSQL + PostGIS
  - Best fit for transactional plus spatial workloads
- Redis
  - High-performance caching and ephemeral state
- Kafka
  - Scalable async eventing for ingestion and downstream processing
- Kubernetes
  - Reliable production orchestration across mixed CPU and GPU workloads
- Terraform
  - Reproducible cloud infrastructure
- GitHub Actions
  - Practical CI/CD default with strong ecosystem support

## 15. Frontend Folder Structure

```text
frontend/
  apps/
    citizen-portal/
      src/
        app/
        components/
        features/
          reports/
          map/
          notifications/
        lib/
        styles/
        tests/
    ops-console/
      src/
        app/
        components/
        features/
          dashboard/
          tickets/
          dispatch/
          analytics/
        lib/
        styles/
        tests/
    engineer-portal/
      src/
        app/
        components/
        features/
          assignments/
          navigation/
          closures/
        lib/
        styles/
        tests/
  packages/
    ui/
    map/
    api-client/
    auth/
    config/
    types/
```

## 16. Backend Folder Structure

```text
backend/
  services/
    api-gateway/
    web-bff/
    identity-service/
    report-service/
    media-service/
    hazard-service/
    geo-service/
    dedupe-service/
    cost-service/
    priority-service/
    ticket-service/
    dispatch-service/
    notification-service/
    audit-service/
    analytics-service/
  packages/
    common/
    config/
    contracts/
    observability/
    authz/
    events/
    testing/
```

## 17. AI Services Folder Structure

```text
ai-services/
  services/
    vision-inference-service/
      app/
      models/
      pipelines/
      schemas/
      tests/
    video-analysis-service/
      app/
      pipelines/
      trackers/
      tests/
    agent-orchestrator-service/
      app/
      agents/
      tools/
      workflows/
      guardrails/
      tests/
    model-management-service/
      app/
      registry/
      evaluation/
      rollout/
      tests/
  packages/
    ml-common/
    geo-utils/
    feature-store/
    prompt-assets/
    agent-contracts/
```

## 18. Docker Folder Structure

```text
docker/
  frontend/
    citizen-portal.Dockerfile
    ops-console.Dockerfile
    engineer-portal.Dockerfile
  backend/
    api-gateway.Dockerfile
    web-bff.Dockerfile
    core-service-base.Dockerfile
  ai/
    vision-inference.Dockerfile
    video-analysis.Dockerfile
    agent-orchestrator.Dockerfile
    model-management.Dockerfile
  local/
    compose.dev.yml
    compose.observability.yml
```

## 19. Infrastructure Folder Structure

```text
infrastructure/
  terraform/
    environments/
      dev/
      qa/
      staging/
      prod/
    modules/
      network/
      kubernetes/
      postgres/
      object-storage/
      redis/
      kafka/
      observability/
      secrets/
      cdn-waf/
      gpu-node-pool/
  kubernetes/
    base/
      namespaces/
      configmaps/
      network-policies/
      ingress/
    overlays/
      dev/
      qa/
      staging/
      prod/
  ci-cd/
    github-actions/
  observability/
    grafana/
    prometheus/
    loki/
    tempo/
```

## 20. Functional Flow by Persona

### Citizen

- Submit new issue with photo or video
- Track issue status on public-facing timeline
- Receive AI-generated but policy-approved updates
- Confirm whether repair outcome matches observed field status

### Engineer

- View assigned jobs by route or district
- Access standard repair instructions and media evidence
- Upload completion proof and field notes
- Mark blockers such as rain, traffic control dependency, or material shortage

### Admin

- Manage users, districts, SLAs, budgets, and escalation policies
- Review AI confidence, model drift, and false-positive rates
- Override priorities and high-cost recommendations
- Export reports for governance and public accountability

## 21. Operational Concerns

### Reliability

- Every media-processing workflow is async and retryable
- Idempotent ticket creation prevents duplicate work orders
- Dead-letter queues for failed inference jobs
- Graceful degradation when AI services are unavailable

### Scalability

- Independent scaling for ingestion, inference, and ticketing workloads
- GPU autoscaling based on queue depth
- CDN caching for public assets and map tiles
- Partitioned event streams for large city workloads

### Observability

- OpenTelemetry traces across gateway, workers, and agents
- Metrics for upload latency, inference time, duplicate merge rate, SLA breach rate, and closure success
- Structured logs with correlation IDs
- Agent trace dashboard with tool-by-tool decision view

### Governance

- Human approval required for budget overrides and mass dispatch
- Model version attached to every hazard decision
- Bias and district fairness monitoring in prioritization
- Full retention and exportable audit history

## 22. Non-Functional Requirements

- Availability target: 99.9 percent for core case management
- Upload acknowledgement under 3 seconds for images under normal conditions
- First-pass image inference under 10 seconds
- Video processing asynchronous with progress tracking
- Multi-tenant support for future expansion across municipalities
- Encryption in transit and at rest
- GDPR-style and local privacy compliance controls if citizen data is stored

## 23. Suggested Delivery Roadmap

### Phase 1: Platform Foundation

- Finalize domain model and OpenAPI contracts
- Provision cloud foundation, networking, Kubernetes, PostgreSQL/PostGIS, object storage, and observability
- Build authentication, API gateway, media upload flow, and base ticket service

### Phase 2: Vision MVP in Production Shape

- Implement image ingestion and object detection
- Store detections, confidence, and geospatial context
- Launch citizen portal, admin queue, and engineer basic workflow

### Phase 3: Workflow Automation

- Add cost estimation, prioritization engine, duplicate detection, and dispatch workflows
- Introduce Temporal-based agent orchestrator with human approval gates
- Add notifications and public tracking timeline

### Phase 4: Video and Advanced Geospatial Intelligence

- Add video analysis pipelines and frame aggregation
- Support route-based municipal vehicle uploads
- Add hotspot clustering and district-level planning dashboards

### Phase 5: Optimization and Governance

- Add model monitoring, shadow deployments, and drift detection
- Add closure QA automation and fairness monitoring
- Expand analytics, contractor workflows, and multi-city tenancy

## 24. Implementation Order Recommendation

1. Identity, API gateway, report intake, and media upload
2. Operational database and PostGIS model
3. Hazard detection pipeline for images
4. Ticket generation and admin review
5. Engineer assignment and closure loop
6. Costing, prioritization, and dedupe
7. Agent orchestration and communication automation
8. Video processing and dispatch optimization

## 25. Architecture Decision Summary

- Use event-driven microservices because vision and video workloads are asynchronous and bursty
- Use PostgreSQL plus PostGIS because the platform is both transactional and geospatial
- Use Kubernetes because the platform mixes web APIs, background workers, and GPU inference
- Use Temporal for multi-agent workflow durability and auditability
- Keep hard business rules outside the LLM and use agents only for bounded reasoning and workflow acceleration
- Require human approval at public-sector risk points such as budget, dispatch override, and closure disputes

This architecture is ready to move into implementation planning and service-by-service delivery.
