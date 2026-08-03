FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir fastapi uvicorn pydantic requests Pillow pyyaml

COPY ai-services /app/ai-services
COPY ai-services/services/agent-orchestrator-service /app

ENV PYTHONPATH=/app/ai-services/packages/geo-utils:/app/ai-services/packages/severity-utils:/app/ai-services/packages/cost-utils:/app/ai-services/packages/budget-utils:/app/ai-services/packages/ticket-utils:/app/ai-services/packages/dispatch-utils:/app/ai-services/packages/notification-utils

EXPOSE 8002

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]
