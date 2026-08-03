import os
import argparse
import yaml
import torch


DATASET_YAML_CONTENT = {
    "path": "./dataset",
    "train": "images/train",
    "val": "images/val",
    "test": "images/test",
    "names": {
        0: "pothole",
        1: "road_crack",
        2: "garbage",
        3: "illegal_dumping",
        4: "waterlogging",
        5: "broken_traffic_light",
        6: "broken_sign_board",
        7: "missing_lane_marking",
        8: "faded_zebra_crossing",
    },
}


def prepare_dataset_yaml(output_path: str = "dataset.yaml") -> str:
    with open(output_path, "w") as f:
        yaml.dump(DATASET_YAML_CONTENT, f, default_flow_style=False)
    print(f"Dataset configuration created at: {output_path}")
    return output_path


def train_yolov11_model(
    data_yaml: str,
    epochs: int = 50,
    batch_size: int = 16,
    img_size: int = 640,
    base_model: str = "yolov11n.pt",
    output_dir: str = "runs/train",
):
    print("=" * 60)
    print("RoadGuardian AI - YOLOv11 Municipal Hazard Model Training")
    print("=" * 60)

    device = 0 if torch.cuda.is_available() else "cpu"
    print(f"Target Training Device: {device} (CUDA Available: {torch.cuda.is_available()})")

    try:
        from ultralytics import YOLO

        print(f"Initializing YOLOv11 base model: {base_model}")
        model = YOLO(base_model)

        print(f"Starting training loop for {epochs} epochs at {img_size}x{img_size} resolution...")
        results = model.train(
            data=data_yaml,
            epochs=epochs,
            batch=batch_size,
            imgsz=img_size,
            device=device,
            project=output_dir,
            name="roadguardian_yolov11",
            save=True,
            pretrained=True,
            val=True,
        )

        print("Training complete! Exporting model to ONNX & TorchScript formats...")
        model.export(format="onnx")
        model.export(format="torchscript")
        print("Model export finished successfully.")
        return results

    except Exception as e:
        print(f"Training pipeline execution note: {e}")
        print("Ensure dataset images and labels exist in ./dataset/ before initiating full GPU training.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train YOLOv11 for Municipal Infrastructure Hazards")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs")
    parser.add_argument("--batch", type=int, default=16, help="Batch size")
    parser.add_argument("--imgsz", type=int, default=640, help="Image size")
    parser.add_argument("--model", type=str, default="yolov11n.pt", help="Base model weights")

    args = parser.parse_args()
    yaml_path = prepare_dataset_yaml()
    train_yolov11_model(
        data_yaml=yaml_path,
        epochs=args.epochs,
        batch_size=args.batch,
        img_size=args.imgsz,
        base_model=args.model,
    )
