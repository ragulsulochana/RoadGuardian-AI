# 📋 Production Readiness & Troubleshooting Checklist

This document provides a production readiness verification list, security hardening steps, database backup commands, and common troubleshooting procedures for **RoadGuardian AI**.

---

## ✅ Production Readiness Checklist

### Security Hardening
- [x] **JWT Secret Key Rotation**: Replaced default `SECRET_KEY` in `.env` with a 256-bit cryptographically secure token.
- [x] **Role-Based Access Control (RBAC)**: Enforced `@require_roles` dependencies on all administrative API endpoints.
- [x] **Database Isolation**: PostgreSQL port `5432` bound only to internal Docker bridge network (`127.0.0.1:5432`).
- [x] **Rate Limiting**: Redis sliding-window rate limiter configured to reject IP flood attacks ($>60\text{ req/min}$).
- [x] **CORS Constraints**: Explicitly allowed production domains in `ALLOWED_ORIGINS`.
- [x] **HTTPS TLS Encryption**: Enabled SSL/TLS 1.3 certificates via Let's Encrypt / NGINX gateway.

### Data Protection & Backups
- [x] **Automated Database Backups**: Daily PostgreSQL `pg_dump` cron jobs scheduled to offsite S3 storage.
- [x] **Media Asset Persistence**: Uploaded hazard photos and audio files stored in persistent MinIO / S3 buckets.

### Monitoring & Operations
- [x] **Prometheus Telemetry**: Enabled metric scraping for FastAPI, NGINX, and AI agents.
- [x] **JSON Logging**: Standardized structured JSON output for log aggregation via Grafana Loki / ELK stack.
- [x] **Auto-restart Policies**: All containers configured with `restart: always`.

---

## 🛠️ Automated Database Backup Command

To create an immediate PostgreSQL PostGIS database dump:
```bash
docker exec -t roadguardian-postgres pg_dump -U postgres roadguardian_db | gzip > backup_$(date +%Y%m%d_%H%M%S).sql.gz
```

To restore database from gzipped dump:
```bash
gunzip -c backup_20260803_120000.sql.gz | docker exec -i roadguardian-postgres psql -U postgres -d roadguardian_db
```

---

## 🔧 Troubleshooting Guide

### Issue 1: Database Connection Failed (`asyncpg.exceptions.CannotConnectNowError`)
- **Root Cause**: Backend service started before PostgreSQL database was fully initialized.
- **Solution**: Ensure `postgres` service has a `healthcheck` block in `docker-compose.yml`. Restart backend:
  ```bash
  docker compose restart backend
  ```

### Issue 2: Vision Model Weight Download Timeout
- **Root Cause**: Slow network connection when downloading PyTorch/YOLOv11 model weights.
- **Solution**: The Vision Inference engine automatically falls back to local OpenCV heuristic segmentation if GPU weights are absent.

### Issue 3: Redis Connection Timeout (`redis.exceptions.ConnectionError`)
- **Solution**: Check Redis status and flush cache if needed:
  ```bash
  docker exec -it roadguardian-redis redis-cli ping
  docker exec -it roadguardian-redis redis-cli FLUSHALL
  ```

### Issue 4: Frontend API Requests Blocked (`CORS Error`)
- **Solution**: Verify that the frontend domain (e.g. `http://localhost:3000`) is listed in `ALLOWED_ORIGINS` in `.env`.
