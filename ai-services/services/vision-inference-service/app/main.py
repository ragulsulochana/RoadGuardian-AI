import sys
import os
from typing import List

from fastapi import FastAPI, File, UploadFile, HTTPException, Query, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

# Ensure parent directory is in python path to import prediction_service
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prediction_service import PredictionService

app = FastAPI(
    title="RoadGuardian AI - Vision Inference Microservice (YOLOv11 + SAM)",
    version="1.0.0",
    description="Production Computer Vision microservice for detecting Potholes, Road Cracks, Garbage, Illegal Dumping, Waterlogging, Broken Signs, Traffic Lights, and Faded Markings.",
)

# Singleton prediction service instance
prediction_service = None


@app.on_event("startup")
def startup_event():
    global prediction_service
    prediction_service = PredictionService()


class BoundingBox(BaseModel):
    x1: int
    y1: int
    x2: int
    y2: int


class DetectionItem(BaseModel):
    class_id: int
    class_name: str
    confidence: float = Field(ge=0.0, le=1.0)
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    bbox: BoundingBox
    estimated_area_sq_m: float | None = None


class PredictImageResponse(BaseModel):
    total_hazards_detected: int
    highest_severity: str
    detections: List[DetectionItem]


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "vision-inference-service",
        "supported_classes": [
            "Pothole", "Road Crack", "Garbage", "Illegal Dumping",
            "Waterlogging", "Broken Traffic Light", "Broken Sign Board",
            "Missing Lane Marking", "Faded Zebra Crossing"
        ],
    }


@app.post("/predict/image", response_model=PredictImageResponse)
async def predict_image(
    file: UploadFile = File(...),
    confidence_threshold: float = Query(default=0.35, ge=0.1, le=1.0),
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")

    contents = await file.read()
    results = prediction_service.predict_image_bytes(contents, conf_threshold=confidence_threshold)
    return results


@app.post("/predict/annotated-image")
async def predict_annotated_image(
    file: UploadFile = File(...),
    confidence_threshold: float = Query(default=0.35, ge=0.1, le=1.0),
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")

    contents = await file.read()
    annotated_bytes = prediction_service.generate_annotated_image(contents, conf_threshold=confidence_threshold)

    return Response(content=annotated_bytes, media_type="image/jpeg")


@app.post("/predict/video")
async def predict_annotated_video(
    file: UploadFile = File(...),
    confidence_threshold: float = Query(default=0.35, ge=0.1, le=1.0),
):
    if not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be a video.")

    contents = await file.read()
    annotated_video_bytes = prediction_service.generate_annotated_video(contents, conf_threshold=confidence_threshold)

    return Response(
        content=annotated_video_bytes,
        media_type="video/mp4",
        headers={"Content-Disposition": "attachment; filename=annotated_road_hazard_video.mp4"},
    )
