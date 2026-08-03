# 🚀 Production Deployment Guide — RoadGuardian AI

This document details how to deploy **RoadGuardian AI** in a high-availability production environment using Docker Compose, NGINX, PostgreSQL 16 PostGIS, Redis 7, and Prometheus monitoring.

---

## 📋 Infrastructure Requirements

| Component | Minimum Specification | Recommended Production |
| :--- | :--- | :--- |
| **CPU** | 4 Cores | 8+ Cores (NVIDIA GPU optional for SAM/YOLO acceleration) |
| **RAM** | 8 GB | 16 GB - 32 GB |
| **Disk Storage** | 50 GB SSD | 250 GB NVMe SSD |
| **OS** | Ubuntu 22.04 LTS / Debian 12 | Ubuntu 22.04 LTS |
| **Container Engine** | Docker v24.0+ | Docker Engine & Docker Compose v2.20+ |

---

## 🛠️ Step-by-Step Production Deployment

### Step 1: Clone Repository & Configure Environment Variables
```bash
git clone https://github.com/municipal-ai/roadguardian-ai.git
cd roadguardian-ai

# Copy production environment configuration template
cp .env.production.example .env

# Edit passwords, JWT secrets, and domain names
nano .env
```

### Step 2: Database Initialization & PostGIS Extensions
The database initializes automatically on container startup via `001_initial_schema.sql` located in `infrastructure/database/migrations/`.

To run database migrations manually:
```bash
docker compose exec backend alembic upgrade head
```

### Step 3: Spin Up Microservices Stack
```bash
# Build and start all 8 microservice containers in detached mode
docker compose up --build -d

# Verify container status
docker compose ps
```

Expected Output:
```
NAME                          STATUS         PORTS
roadguardian-postgres         healthy        0.0.0.0:5432->5432/tcp
roadguardian-redis            healthy        0.0.0.0:6379->6379/tcp
roadguardian-backend          running        0.0.0.0:8000->8000/tcp
roadguardian-ai-vision        running        0.0.0.0:8001->8001/tcp
roadguardian-ai-orchestrator  running        0.0.0.0:8002->8002/tcp
roadguardian-frontend         running        0.0.0.0:3000->80/tcp
roadguardian-gateway          running        0.0.0.0:80->80/tcp
roadguardian-prometheus       running        0.0.0.0:9090->9090/tcp
```

### Step 4: SSL Certificate Setup (Certbot / Let's Encrypt)
To enable HTTPS TLS encryption on NGINX gateway:
```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d roadguardian.city -d api.roadguardian.city
```

---

## 🔍 Health Checks & Verification

Verify API health:
```bash
curl http://localhost/health
```
Response:
`{"status":"UP","gateway":"nginx"}`

Verify Master Multi-Agent Orchestrator health:
```bash
curl http://localhost/orchestrator/metrics
```
