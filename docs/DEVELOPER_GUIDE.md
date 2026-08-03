# 📘 Developer & Architecture Guide — RoadGuardian AI

Welcome to the **RoadGuardian AI** developer guide. This document provides instructions for developing, testing, and extending the multi-agent municipal infrastructure platform.

---

## 📂 Codebase Directory Layout

```
.
├── ai-services/                          # AI Microservices & Specialized Agents
│   ├── packages/                         # Modular AI Utilities & Agents
│   │   ├── budget-utils/                 # Municipal Budget AI Agent
│   │   ├── cost-utils/                   # Cost Estimation AI Agent
│   │   ├── dispatch-utils/               # Crew Logistics & Dispatch AI Agent
│   │   ├── geo-utils/                    # Geo Intelligence AI Agent
│   │   ├── notification-utils/           # Omnichannel Notification AI Agent
│   │   ├── severity-utils/               # Risk Index & SLA Severity AI Agent
│   │   └── ticket-utils/                 # Engineering Repair Ticket AI Agent
│   └── services/
│       ├── agent-orchestrator-service/   # Master Multi-Agent Orchestrator
│       └── vision-inference-service/     # YOLOv11 + SAM Vision Inference Engine
├── backend/                              # FastAPI Core Microservice
│   ├── app/
│   │   ├── api/v1/endpoints/             # REST API Endpoint Routers
│   │   ├── core/                         # Auth, Security, & JSON Logging
│   │   ├── repositories/                 # SQLAlchemy Async Data Repositories
│   │   ├── schemas/                      # Pydantic DTO Validation Schemas
│   │   └── services/                     # Business Logic Services & AI Wrappers
│   ├── database/                         # SQLAlchemy Models & Enums
│   └── tests/                            # Pytest Test Suites
├── docker/                               # Production & Local Dockerfiles
├── frontend/                             # React + Tailwind CSS Web Application
│   └── src/
│       ├── components/                   # Citizen, Admin, Engineer, & Analytics Views
│       ├── lib/                          # ApiClient HTTP Service
│       └── types/                        # TypeScript Interfaces
└── docs/                                 # Technical Architecture & Guides
```

---

## 🧪 Testing Suite Instructions

Run all backend, security, AI, and integration test suites:

```bash
# Run all Python compilation checks
python -c "import glob, py_compile; [py_compile.compile(f) for f in glob.glob('**/*.py', recursive=True)]"

# Run Pytest suite
pytest backend/tests/

# Run specific test modules
pytest backend/tests/test_multi_agent_orchestrator.py
pytest backend/tests/test_security_and_auth.py
pytest backend/tests/test_full_system_integration.py
```

### Frontend Web Build Verification
```bash
cd frontend
npm ci
npm run build
```

---

## 🔌 Core REST API Endpoints Overview

| Service | Method | Path | Description |
| :--- | :--- | :--- | :--- |
| **Auth** | `POST` | `/api/v1/auth/login/citizen` | Citizen JWT authentication. |
| **Auth** | `POST` | `/api/v1/auth/login/engineer` | Field Engineer login. |
| **Auth** | `POST` | `/api/v1/auth/login/admin` | Municipal Admin login. |
| **Reports** | `POST` | `/api/v1/reports` | Submit citizen complaint report. |
| **Reports** | `GET` | `/api/v1/reports/track/{code}` | Track report status by code (`RG-XXXX-XXXXXX`). |
| **Priorities** | `POST` | `/api/v1/priorities/calculate` | Compute multi-factor severity risk index (0–100). |
| **Costs** | `POST` | `/api/v1/costs/quotation` | Generate 9-item material & labor repair quotation. |
| **Budget** | `POST` | `/api/v1/budget/upload-pdf` | Extract & summarize municipal budget PDF. |
| **Tickets** | `POST` | `/api/v1/tickets/auto-generate` | Auto-generate engineering work order ticket. |
| **Tickets** | `GET` | `/api/v1/tickets/{id}/pdf` | Stream downloadable PDF work order report. |
| **Dispatch** | `POST` | `/api/v1/dispatch/recommendations` | Optimize crew, vehicle, route, and schedule. |
| **Notifications**| `POST` | `/api/v1/notifications/dispatch` | Dispatch 5-channel alerts (Email, SMS, WA, Push, In-App). |
| **Analytics** | `GET` | `/api/v1/analytics/dashboard/full` | Get GIS heatmaps, leaderboards, & 12-month trends. |
| **Orchestrator** | `POST` | `/orchestrator/process-report` | Run 9-agent master orchestration pipeline. |
