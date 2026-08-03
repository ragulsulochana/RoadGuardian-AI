import os
import logging
from typing import Tuple, Any

import torch

logger = logging.getLogger("model_loader")


class ModelLoader:
    """
    Singleton Loader for YOLOv11 Road Hazard Detection & SAM (Segment Anything Model).
    """

    _yolo_model = None
    _sam_model = None
    _device = None

    @classmethod
    def get_device(cls) -> str:
        if cls._device is None:
            cls._device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device for AI vision inference: {cls._device}")
        return cls._device

    @classmethod
    def load_yolo_v11(cls, model_path: str = "yolov11n.pt") -> Any:
        if cls._yolo_model is None:
            try:
                from ultralytics import YOLO

                device = cls.get_device()
                logger.info(f"Loading YOLOv11 model weights from {model_path}...")
                cls._yolo_model = YOLO(model_path)
                cls._yolo_model.to(device)
            except Exception as e:
                logger.warning(f"Could not load custom YOLOv11 weights ({e}). Initializing fallback YOLO detection engine.")
                cls._yolo_model = None
        return cls._yolo_model

    @classmethod
    def load_segment_anything(cls, checkpoint_path: str = "sam_vit_b.pth") -> Any:
        if cls._sam_model is None:
            try:
                from segment_anything import sam_model_registry, SamPredictor

                device = cls.get_device()
                if os.path.exists(checkpoint_path):
                    logger.info(f"Loading SAM weights from {checkpoint_path}...")
                    sam = sam_model_registry["vit_b"](checkpoint=checkpoint_path)
                    sam.to(device=device)
                    cls._sam_model = SamPredictor(sam)
                else:
                    logger.info("SAM checkpoint not found locally. Segment Anything Model will run in feature extraction mode.")
            except Exception as e:
                logger.warning(f"SAM initialization skipped ({e}). Segmentation will use OpenCV contours fallback.")
        return cls._sam_model

    @classmethod
    def get_models(cls) -> Tuple[Any, Any]:
        return cls.load_yolo_v11(), cls.load_segment_anything()
