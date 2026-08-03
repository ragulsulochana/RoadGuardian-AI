import io
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_upload_image_endpoint():
    file_bytes = b"fake_image_bytes_content"
    file = ("test_pothole.jpg", io.BytesIO(file_bytes), "image/jpeg")
    response = client.post("/api/v1/media/upload/image", files={"file": file})
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["mime_type"] == "image/jpeg"
    assert data["media_type"] == "image"


def test_upload_video_endpoint():
    file_bytes = b"fake_video_bytes_content"
    file = ("road_inspection.mp4", io.BytesIO(file_bytes), "video/mp4")
    response = client.post("/api/v1/media/upload/video", files={"file": file})
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["mime_type"] == "video/mp4"
    assert data["media_type"] == "video"


def test_upload_voice_complaint_endpoint():
    file_bytes = b"fake_voice_audio_bytes"
    file = ("citizen_voice_memo.mp4", io.BytesIO(file_bytes), "audio/mp4")
    response = client.post("/api/v1/media/upload/voice", files={"file": file})
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["media_type"] == "audio"


def test_create_and_track_complaint():
    payload = {
        "title": "Deep Pothole near School Gate",
        "description": "Hazardous pothole causing vehicle slowdown and safety risk.",
        "latitude": 13.0827,
        "longitude": 80.2707,
        "address_text": "Anna Salai Signal",
    }
    response = client.post("/api/v1/reports", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "tracking_code" in data
    tracking_code = data["tracking_code"]

    # Test track complaint
    track_resp = client.get(f"/api/v1/reports/track/{tracking_code}")
    assert track_resp.status_code == 200
    assert track_resp.json()["title"] == "Deep Pothole near School Gate"

    # Test track timeline
    timeline_resp = client.get(f"/api/v1/reports/track/{tracking_code}/timeline")
    assert timeline_resp.status_code == 200
    assert len(timeline_resp.json()["timeline"]) == 4


def test_list_all_complaints_pagination_and_filtering():
    response = client.get("/api/v1/reports?page=1&page_size=5&sort_by=created_at_desc")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "meta" in data
    assert data["meta"]["page"] == 1
