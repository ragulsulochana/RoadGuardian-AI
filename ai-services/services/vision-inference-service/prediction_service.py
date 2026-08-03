import io
import os
import tempfile
import cv2
import numpy as np
from PIL import Image

from model_loader import ModelLoader
from inference_pipeline import VisionInferencePipeline


class PredictionService:
    def __init__(self):
        yolo_model, sam_predictor = ModelLoader.get_models()
        self.pipeline = VisionInferencePipeline(yolo_model=yolo_model, sam_predictor=sam_predictor)

    def predict_image_bytes(self, image_bytes: bytes, conf_threshold: float = 0.35) -> dict:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image_np = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        detections = self.pipeline.run_detection(image_np, conf_threshold=conf_threshold)

        highest_severity = "NONE"
        severity_order = ["NONE", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
        for d in detections:
            if severity_order.index(d["severity"]) > severity_order.index(highest_severity):
                highest_severity = d["severity"]

        return {
            "total_hazards_detected": len(detections),
            "highest_severity": highest_severity,
            "detections": detections,
        }

    def generate_annotated_image(self, image_bytes: bytes, conf_threshold: float = 0.35) -> bytes:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image_np = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        detections = self.pipeline.run_detection(image_np, conf_threshold=conf_threshold)
        annotated_np = self.pipeline.annotate_image(image_np, detections)

        is_success, buffer = cv2.imencode(".jpg", annotated_np)
        if not is_success:
            raise ValueError("Could not encode annotated image.")

        return buffer.tobytes()

    def generate_annotated_video(self, video_bytes: bytes, conf_threshold: float = 0.35) -> bytes:
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as in_file:
            in_file.write(video_bytes)
            in_file_path = in_file.name

        out_file_path = tempfile.mktemp(suffix=".mp4")

        try:
            self.pipeline.process_video(in_file_path, out_file_path, conf_threshold=conf_threshold)
            with open(out_file_path, "rb") as out_file:
                annotated_video_bytes = out_file.read()
            return annotated_video_bytes
        finally:
            if os.path.exists(in_file_path):
                os.remove(in_file_path)
            if os.path.exists(out_file_path):
                os.remove(out_file_path)
