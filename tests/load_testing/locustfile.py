import random
from locust import HttpUser, task, between


class RoadGuardianLoadTestUser(HttpUser):
    """
    Locust Load Testing User Script.
    Simulates high-concurrency traffic from Citizens, Field Engineers, and Ops Administrators.
    """

    wait_time = between(0.5, 2.0)

    @task(3)
    def check_health(self):
        self.client.get("/api/v1/health")

    @task(2)
    def fetch_dashboard_overview(self):
        self.client.get("/api/v1/analytics/dashboard/overview")

    @task(2)
    def fetch_leaflet_geojson(self):
        self.client.get("/api/v1/geo/leaflet-geojson")

    @task(1)
    def submit_citizen_complaint(self):
        payload = {
            "title": f"Load Test Hazard Report #{random.randint(1000, 9999)}",
            "description": "Simulated citizen complaint for high-concurrency API performance testing.",
            "hazard_type_id": "00000000-0000-0000-0000-000000000001",
            "latitude": 13.0827 + (random.random() - 0.5) * 0.05,
            "longitude": 80.2707 + (random.random() - 0.5) * 0.05,
            "address_text": "Anna Salai Main Road, Chennai",
        }
        self.client.post("/api/v1/reports", json=payload)

    @task(1)
    def calculate_hazard_severity(self):
        payload = {
            "hazard_case_id": f"HZ-LOAD-{random.randint(100, 999)}",
            "hazard_type": "Pothole",
            "hazard_size_sq_m": round(random.uniform(0.5, 4.0), 1),
            "road_category": "Arterial Road",
            "traffic_density": "High",
        }
        self.client.post("/api/v1/priorities/calculate", json=payload)
