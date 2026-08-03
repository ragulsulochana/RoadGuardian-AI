# 🛣️ RoadGuardian AI — Production Agentic Infrastructure Platform

> **Agentic AI & Computer Vision Powered Municipal Infrastructure Management Platform**  
> *Production-Ready Multi-Agent System for Pothole Detection, Geocoding, Priority Scoring, Repair Cost Estimation, Work Order Automation, Logistics Dispatch, and Omnichannel Citizen Communication.*

---

## 🌟 Executive Overview

**RoadGuardian AI** is an enterprise-grade, agentic municipal infrastructure intelligence platform. It transforms civic road hazard management from slow manual ticketing to an **autonomous, 9-agent AI pipeline**.

- **9 Specialized AI Agents**: Vision, Geo, Severity, Cost, Budget, Repair Ticket, Dispatch, Notification, and Analytics.
- **Computer Vision Inference**: YOLOv11 object detection + Segment Anything Model (SAM) segmentation for 9 hazard classes (*Potholes, Cracks, Garbage, Waterlogging, Signs, Markings*).
- **Spatial GIS Intelligence**: EXIF GPS extraction, OpenStreetMap / Google Maps reverse geocoding, and Haversine spatial duplicate clustering.
- **Explainable Multi-Factor Risk Index**: Dynamic priority scoring (0–100) based on hazard size, road category, traffic density, school/hospital proximity, and weather.
- **9-Item Operational Cost Estimation**: Material volume calculation (Concrete, Asphalt, Paint, Steel), labor crew hours, equipment rental, transport, and fuel.
- **Automated Engineering Work Orders**: Step-by-step repair procedures, required materials checklists, SLA deadlines, and downloadable PDF work order reports.
- **Logistics Dispatch Optimization**: Automated crew, vehicle, route, and schedule assignment.
- **Omnichannel Communication**: 5-channel alerts (*Email, SMS, WhatsApp, Push, In-App*).
- **Responsive Multi-Role Web App**: React + Tailwind CSS web interface for Citizens, Field Engineers, and Ops Control Center.

---

## 🏗️ System Architecture

```mermaid
graph TD
    User["📱 Citizen / Field Engineer / Admin"] --> Gateway["🌐 NGINX Gateway (Port 80)"]
    Gateway --> Frontend["🎨 React Frontend (Port 3000)"]
    Gateway --> CoreAPI["⚡ FastAPI Core Backend (Port 8000)"]
    Gateway --> VisionInference["👁️ Vision Inference Service (Port 8001)"]
    Gateway --> Orchestrator["🤖 Master Multi-Agent Orchestrator (Port 8002)"]

    CoreAPI --> Postgres[("🐘 PostgreSQL 16 + PostGIS")]
    CoreAPI --> Redis[("⚡ Redis 7 Rate Limiter & Cache")]

    Orchestrator --> AgentVision["Vision Agent"]
    Orchestrator --> AgentGeo["Geo Agent"]
    Orchestrator --> AgentSeverity["Severity Agent"]
    Orchestrator --> AgentCost["Cost Agent"]
    Orchestrator --> AgentBudget["Budget Agent"]
    Orchestrator --> AgentRepair["Repair Ticket Agent"]
    Orchestrator --> AgentDispatch["Dispatch Agent"]
    Orchestrator --> AgentNotification["Notification Agent"]
    Orchestrator --> AgentAnalytics["Analytics Agent"]
```

---

## 🔄 End-to-End Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Citizen
    participant Gateway as NGINX Gateway
    participant Backend as FastAPI Backend
    participant Orchestrator as Master AI Orchestrator
    participant Vision as Vision Agent (YOLOv11)
    participant Geo as Geo Intelligence Agent
    participant Severity as Severity AI Agent
    participant Cost as Cost Estimation Agent
    participant Dispatch as Dispatch AI Agent
    participant Notif as Notification Agent

    Citizen->>Gateway: Submit Hazard Complaint (Photo + GPS)
    Gateway->>Backend: POST /api/v1/reports
    Backend->>Orchestrator: Trigger End-to-End Pipeline
    Orchestrator->>Vision: Run YOLOv11 + SAM Segmentation
    Vision-->>Orchestrator: Hazard Class: Pothole (Confidence 96%, Area 2.5m²)
    Orchestrator->>Geo: Reverse Geocode GPS (13.0827, 80.2707)
    Geo-->>Orchestrator: Anna Salai, Ward 4, Chennai
    Orchestrator->>Severity: Evaluate Multi-Factor Risk
    Severity-->>Orchestrator: Priority Score: 88/100 (CRITICAL, 12h SLA)
    Orchestrator->>Cost: Generate 9-Item Repair Quotation
    Cost-->>Orchestrator: Estimated Budget: ₹18,450 INR
    Orchestrator->>Dispatch: Optimize Engineer & Crew Routing
    Dispatch-->>Orchestrator: Crew: Zone 4 Asphalt Team A (Vehicle: TRUCK-Z4-01)
    Orchestrator->>Notif: Dispatch Omnichannel Alerts
    Notif-->>Citizen: SMS & WhatsApp: Report RG-CHEN-849201 Dispatched!
    Backend-->>Citizen: Return Tracking Code & Initial Summary
```

---

## 🗄️ Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ USERS : employs
    ORGANIZATIONS ||--o{ COMPLAINTS : manages
    USERS ||--o{ COMPLAINTS : submits
    COMPLAINTS ||--o| HAZARD_CASES : identifies
    HAZARD_CASES ||--o| REPAIR_TICKETS : generates
    REPAIR_TICKETS ||--o{ TICKET_ASSIGNMENTS : assigns
    USERS ||--o{ TICKET_ASSIGNMENTS : assigned_to
    REPAIR_TICKETS ||--o| COST_ESTIMATES : calculates
    REPAIR_TICKETS ||--o{ CLOSURE_EVIDENCE : verifies
```

---

## 🚀 Quick Start Guide

### Prerequisites
- **Docker & Docker Compose** (v24.0+)
- **Python** 3.11+
- **Node.js** 18+

### 1. Launch with Docker Compose
```bash
# Clone repository and spin up entire microservice stack
docker compose up --build -d
```
Access points:
- **Web Application**: `http://localhost:3000` (or `http://localhost`)
- **FastAPI Core API Docs**: `http://localhost:8000/docs`
- **Vision Inference Swagger**: `http://localhost:8001/docs`
- **Agent Orchestrator Swagger**: `http://localhost:8002/docs`
- **Prometheus Metrics**: `http://localhost:9090`

### 2. Manual Development Setup

#### Backend FastAPI Setup
```bash
# Navigate to workspace root
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

---

## 📚 Documentation Index

- [📘 Developer Guide](docs/DEVELOPER_GUIDE.md) — Local environment setup, project structure, and code standards.
- [🚀 Deployment Guide](docs/DEPLOYMENT_GUIDE.md) — Production Docker Compose, NGINX gateway, SSL certificates, and database migrations.
- [📋 Production Readiness Checklist](docs/PRODUCTION_CHECKLIST.md) — Security hardening, monitoring, backups, and troubleshooting guide.
