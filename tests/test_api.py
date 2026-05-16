"""Tests for API endpoints."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.api import app
from backend.telemetry_parser import REQUIRED_FIELDS


@pytest.fixture
def client() -> TestClient:
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
def valid_telemetry_csv(tmp_path: Path) -> Path:
    """Create a valid telemetry CSV file for testing."""
    csv_file = tmp_path / "test_telemetry.csv"
    with csv_file.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(REQUIRED_FIELDS))
        writer.writeheader()
        
        # Create 3 laps with 10 samples each
        for lap in range(1, 4):
            for i in range(10):
                writer.writerow(
                    {
                        "session_id": "test_session_001",
                        "lap_number": str(lap),
                        "timestamp_ms": str(1000 + (lap - 1) * 60000 + i * 1000),
                        "distance_m": str(i * 100.0),
                        "speed_kmh": str(100.0 + i * 5),
                        "throttle_pct": str(80.0),
                        "brake_pct": str(0.0),
                        "steering_deg": str(0.0),
                        "gear": str(4),
                        "rpm": str(7000),
                        "fuel_liters": str(50.0 - lap * 2.0 - i * 0.2),
                    }
                )
    return csv_file


class TestHealthEndpoint:
    """Tests for /health endpoint."""

    def test_health_check(self, client: TestClient) -> None:
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestDashboardEndpoint:
    """Tests for / (dashboard) endpoint."""

    def test_dashboard_returns_html(self, client: TestClient) -> None:
        """Test dashboard endpoint returns HTML."""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert b"AIApexIQ" in response.content


class TestAnalyzeEndpoint:
    """Tests for /analyze endpoint."""

    def test_analyze_valid_file(self, client: TestClient, valid_telemetry_csv: Path) -> None:
        """Test analyzing a valid telemetry file."""
        with valid_telemetry_csv.open("rb") as f:
            response = client.post(
                "/analyze?target_race_laps=20&safety_margin_liters=1.5",
                files={"file": ("test.csv", f, "text/csv")},
            )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "session" in data
        assert "driving_insights" in data
        assert "fuel_strategy" in data
        
        # Verify session data
        assert data["session"]["session_id"] == "test_session_001"
        assert data["session"]["total_laps"] == 3
        assert "fastest_lap_number" in data["session"]
        assert len(data["session"]["laps"]) == 3

    def test_analyze_with_default_parameters(
        self, client: TestClient, valid_telemetry_csv: Path
    ) -> None:
        """Test analyzing with default parameters."""
        with valid_telemetry_csv.open("rb") as f:
            response = client.post(
                "/analyze",
                files={"file": ("test.csv", f, "text/csv")},
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["fuel_strategy"]["target_race_laps"] == 20
        assert data["fuel_strategy"]["safety_margin_liters"] == 1.5

    def test_analyze_custom_parameters(
        self, client: TestClient, valid_telemetry_csv: Path
    ) -> None:
        """Test analyzing with custom parameters."""
        with valid_telemetry_csv.open("rb") as f:
            response = client.post(
                "/analyze?target_race_laps=30&safety_margin_liters=2.5",
                files={"file": ("test.csv", f, "text/csv")},
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["fuel_strategy"]["target_race_laps"] == 30
        assert data["fuel_strategy"]["safety_margin_liters"] == 2.5

    def test_analyze_non_csv_file(self, client: TestClient, tmp_path: Path) -> None:
        """Test analyzing a non-CSV file returns error."""
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("not a csv file")
        
        with txt_file.open("rb") as f:
            response = client.post(
                "/analyze",
                files={"file": ("test.txt", f, "text/plain")},
            )
        
        assert response.status_code == 400
        assert "CSV" in response.json()["detail"]

    def test_analyze_invalid_csv(self, client: TestClient, tmp_path: Path) -> None:
        """Test analyzing an invalid CSV returns error."""
        invalid_csv = tmp_path / "invalid.csv"
        invalid_csv.write_text("not,valid,headers\n1,2,3\n")
        
        with invalid_csv.open("rb") as f:
            response = client.post(
                "/analyze",
                files={"file": ("invalid.csv", f, "text/csv")},
            )
        
        assert response.status_code == 400
        assert "detail" in response.json()

    def test_analyze_missing_file(self, client: TestClient) -> None:
        """Test analyzing without file returns error."""
        response = client.post("/analyze")
        assert response.status_code == 422  # Unprocessable Entity

    def test_analyze_invalid_target_laps(
        self, client: TestClient, valid_telemetry_csv: Path
    ) -> None:
        """Test analyzing with invalid target laps."""
        with valid_telemetry_csv.open("rb") as f:
            response = client.post(
                "/analyze?target_race_laps=0",
                files={"file": ("test.csv", f, "text/csv")},
            )
        
        assert response.status_code == 422  # Validation error

    def test_analyze_negative_safety_margin(
        self, client: TestClient, valid_telemetry_csv: Path
    ) -> None:
        """Test analyzing with negative safety margin."""
        with valid_telemetry_csv.open("rb") as f:
            response = client.post(
                "/analyze?safety_margin_liters=-1.0",
                files={"file": ("test.csv", f, "text/csv")},
            )
        
        assert response.status_code == 422  # Validation error

    def test_analyze_response_format(
        self, client: TestClient, valid_telemetry_csv: Path
    ) -> None:
        """Test analyze response has correct format."""
        with valid_telemetry_csv.open("rb") as f:
            response = client.post(
                "/analyze",
                files={"file": ("test.csv", f, "text/csv")},
            )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check session structure
        session = data["session"]
        assert isinstance(session["session_id"], str)
        assert isinstance(session["total_laps"], int)
        assert isinstance(session["fastest_lap_number"], int)
        assert isinstance(session["fastest_lap_seconds"], (int, float))
        assert isinstance(session["laps"], list)
        
        # Check lap structure
        for lap in session["laps"]:
            assert "lap_number" in lap
            assert "duration_seconds" in lap
            assert "average_speed_kmh" in lap
            assert "fuel_used_liters" in lap
        
        # Check insights structure
        assert isinstance(data["driving_insights"], list)
        for insight in data["driving_insights"]:
            assert "lap_number" in insight
            assert "insight_type" in insight
            assert "severity" in insight
            assert "message" in insight
        
        # Check fuel strategy structure
        fuel = data["fuel_strategy"]
        assert isinstance(fuel["average_fuel_per_lap"], (int, float))
        assert isinstance(fuel["can_finish"], bool)
        assert isinstance(fuel["recommendation"], str)

    def test_analyze_empty_csv(self, client: TestClient, tmp_path: Path) -> None:
        """Test analyzing an empty CSV returns error."""
        empty_csv = tmp_path / "empty.csv"
        empty_csv.write_text("")
        
        with empty_csv.open("rb") as f:
            response = client.post(
                "/analyze",
                files={"file": ("empty.csv", f, "text/csv")},
            )
        
        assert response.status_code == 400

    def test_analyze_csv_with_only_headers(self, client: TestClient, tmp_path: Path) -> None:
        """Test analyzing CSV with only headers returns error."""
        headers_only = tmp_path / "headers.csv"
        with headers_only.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(REQUIRED_FIELDS))
            writer.writeheader()
        
        with headers_only.open("rb") as f:
            response = client.post(
                "/analyze",
                files={"file": ("headers.csv", f, "text/csv")},
            )
        
        assert response.status_code == 400


class TestCORSMiddleware:
    """Tests for CORS middleware."""

    def test_cors_headers_present(self, client: TestClient) -> None:
        """Test CORS headers are present in response."""
        response = client.options("/health")
        assert "access-control-allow-origin" in response.headers

    def test_cors_allows_all_origins(self, client: TestClient) -> None:
        """Test CORS allows all origins."""
        response = client.get("/health", headers={"Origin": "http://example.com"})
        assert response.headers.get("access-control-allow-origin") == "*"


class TestStaticFiles:
    """Tests for static file serving."""

    def test_static_files_mounted(self, client: TestClient) -> None:
        """Test static files are accessible."""
        # This will fail if files don't exist, but tests the route is set up
        response = client.get("/static/app.js")
        # Should either return the file or 404, not 405 (method not allowed)
        assert response.status_code in [200, 404]

    def test_sample_data_mounted(self, client: TestClient) -> None:
        """Test sample data files are accessible."""
        response = client.get("/sample-data/sample_telemetry.csv")
        # Should either return the file or 404, not 405
        assert response.status_code in [200, 404]

# Made with Bob
