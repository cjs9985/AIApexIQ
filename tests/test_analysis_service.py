"""Tests for analysis service module."""

from __future__ import annotations

import csv
import tempfile
from pathlib import Path

import pytest

from backend.analysis_service import analyze_telemetry_file
from backend.telemetry_parser import REQUIRED_FIELDS, TelemetryParseError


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
                        "throttle_pct": str(80.0 if i < 8 else 90.0),
                        "brake_pct": str(0.0 if i < 7 else 20.0),
                        "steering_deg": str(0.0 if i < 5 else 15.0),
                        "gear": str(4 if i < 8 else 5),
                        "rpm": str(7000 + i * 100),
                        "fuel_liters": str(50.0 - lap * 2.0 - i * 0.2),
                    }
                )
    return csv_file


class TestAnalyzeTelemetryFile:
    """Tests for analyze_telemetry_file function."""

    def test_analyze_valid_file(self, valid_telemetry_csv: Path) -> None:
        """Test analyzing a valid telemetry file."""
        result = analyze_telemetry_file(
            valid_telemetry_csv,
            target_race_laps=20,
            safety_margin_liters=1.5,
        )

        # Check session data
        assert "session" in result
        assert result["session"]["session_id"] == "test_session_001"
        assert result["session"]["total_laps"] == 3
        assert "fastest_lap_number" in result["session"]
        assert "fastest_lap_seconds" in result["session"]
        assert len(result["session"]["laps"]) == 3

        # Check driving insights
        assert "driving_insights" in result
        assert isinstance(result["driving_insights"], list)

        # Check fuel strategy
        assert "fuel_strategy" in result
        assert "average_fuel_per_lap" in result["fuel_strategy"]
        assert "current_fuel_liters" in result["fuel_strategy"]
        assert "can_finish" in result["fuel_strategy"]
        assert "recommendation" in result["fuel_strategy"]

    def test_analyze_with_custom_parameters(self, valid_telemetry_csv: Path) -> None:
        """Test analyzing with custom race parameters."""
        result = analyze_telemetry_file(
            valid_telemetry_csv,
            target_race_laps=30,
            safety_margin_liters=2.5,
        )

        assert result["fuel_strategy"]["target_race_laps"] == 30
        assert result["fuel_strategy"]["safety_margin_liters"] == 2.5

    def test_analyze_invalid_file(self, tmp_path: Path) -> None:
        """Test analyzing an invalid file raises error."""
        invalid_file = tmp_path / "invalid.csv"
        invalid_file.write_text("not,valid,csv\n1,2,3\n")

        with pytest.raises(TelemetryParseError):
            analyze_telemetry_file(invalid_file)

    def test_analyze_nonexistent_file(self) -> None:
        """Test analyzing a nonexistent file raises error."""
        with pytest.raises(FileNotFoundError):
            analyze_telemetry_file(Path("/nonexistent/file.csv"))

    def test_lap_data_structure(self, valid_telemetry_csv: Path) -> None:
        """Test lap data has correct structure."""
        result = analyze_telemetry_file(valid_telemetry_csv)
        
        for lap in result["session"]["laps"]:
            assert "lap_number" in lap
            assert "duration_seconds" in lap
            assert "average_speed_kmh" in lap
            assert "fuel_used_liters" in lap
            assert "sample_count" in lap

    def test_driving_insights_structure(self, valid_telemetry_csv: Path) -> None:
        """Test driving insights have correct structure."""
        result = analyze_telemetry_file(valid_telemetry_csv)
        
        for insight in result["driving_insights"]:
            assert "lap_number" in insight
            assert "insight_type" in insight
            assert "severity" in insight
            assert "message" in insight
            assert "time_loss_estimate_seconds" in insight

    def test_fuel_strategy_structure(self, valid_telemetry_csv: Path) -> None:
        """Test fuel strategy has correct structure."""
        result = analyze_telemetry_file(valid_telemetry_csv)
        fuel = result["fuel_strategy"]
        
        assert "average_fuel_per_lap" in fuel
        assert "current_fuel_liters" in fuel
        assert "estimated_laps_remaining" in fuel
        assert "completed_laps" in fuel
        assert "target_race_laps" in fuel
        assert "laps_to_finish" in fuel
        assert "fuel_needed_to_finish_liters" in fuel
        assert "safety_margin_liters" in fuel
        assert "fuel_delta_liters" in fuel
        assert "can_finish" in fuel
        assert "recommended_refuel_liters" in fuel
        assert "status" in fuel
        assert "recommendation" in fuel

    def test_fastest_lap_identification(self, valid_telemetry_csv: Path) -> None:
        """Test fastest lap is correctly identified."""
        result = analyze_telemetry_file(valid_telemetry_csv)
        
        fastest_lap_num = result["session"]["fastest_lap_number"]
        assert 1 <= fastest_lap_num <= 3
        
        # Verify it's actually the fastest
        laps = result["session"]["laps"]
        fastest_time = min(lap["duration_seconds"] for lap in laps)
        fastest_lap = next(lap for lap in laps if lap["lap_number"] == fastest_lap_num)
        assert fastest_lap["duration_seconds"] == fastest_time

    def test_fuel_consumption_calculation(self, valid_telemetry_csv: Path) -> None:
        """Test fuel consumption is calculated correctly."""
        result = analyze_telemetry_file(valid_telemetry_csv)
        
        avg_fuel = result["fuel_strategy"]["average_fuel_per_lap"]
        assert avg_fuel > 0
        
        # Check individual lap fuel usage
        for lap in result["session"]["laps"]:
            assert lap["fuel_used_liters"] >= 0

    def test_target_race_laps_validation(self, valid_telemetry_csv: Path) -> None:
        """Test that target race laps must be greater than completed laps."""
        from backend.fuel_strategy import FuelStrategyError
        
        # This should fail because target_race_laps (3) <= completed_laps (3)
        with pytest.raises(FuelStrategyError, match="greater than completed laps"):
            analyze_telemetry_file(
                valid_telemetry_csv,
                target_race_laps=3,
                safety_margin_liters=1.5,
            )

    def test_negative_safety_margin_validation(self, valid_telemetry_csv: Path) -> None:
        """Test that safety margin cannot be negative."""
        from backend.fuel_strategy import FuelStrategyError
        
        with pytest.raises(FuelStrategyError, match="cannot be negative"):
            analyze_telemetry_file(
                valid_telemetry_csv,
                target_race_laps=20,
                safety_margin_liters=-1.0,
            )

# Made with Bob
