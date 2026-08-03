from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_reverse_geocode_endpoint():
    payload = {"latitude": 13.0827, "longitude": 80.2707}
    response = client.post("/api/v1/geo/reverse-geocode", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "formatted_address" in data
    assert "road_name" in data
    assert "google_maps_url" in data
    assert "openstreetmap_url" in data
    assert "location_confidence" in data


def test_nearest_depot_endpoint():
    payload = {"latitude": 13.0827, "longitude": 80.2707}
    response = client.post("/api/v1/geo/nearest-depot", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "distance_km" in data


def test_spatial_duplicates_check():
    payload = {"latitude": 13.0827, "longitude": 80.2707, "radius_meters": 500.0}
    response = client.post("/api/v1/geo/duplicates", json=payload)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_leaflet_geojson_endpoint():
    response = client.get("/api/v1/geo/leaflet-geojson")
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "FeatureCollection"
    assert "features" in data
