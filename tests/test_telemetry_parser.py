"""Tests for telemetry parser module."""

from __future__ import annotations

import csv
import tempfile
from pathlib import Path

import pytest

from backend.telemetry_parser import (
    REQUIRED_FIELDS,
    LapSummary,
    SessionSummary,
    TelemetryParseError,
    TelemetrySample,
    group_samples_by_lap,
    load_telemetry_csv,
    parse_optional_float,
    parse_sample,
    summarize_lap,
    summarize_session,
    validate_headers,
)


@pytest.fixture
def sample_telemetry_row() -> dict[str, str]:
    """Create a valid telemetry row."""
    return {
        "session_id": "test_session_001",
        "lap_number": "1",
        "timestamp_ms": "1000",
        "distance_m": "100.5",
        "speed_kmh": "120.0",
        "throttle_pct": "85.0",
        "brake_pct": "0.0",
        "steering_deg": "5.0",
        "gear": "4",
        "rpm": "7500",
        "fuel_liters": "45.5",
        "latitude": "40.7128",
        "longitude": "-74.0060",
    }


@pytest.fixture
def sample_telemetry_samples() -> list[TelemetrySample]:
    """Create sample telemetry data for two laps."""
    samples = []
    for lap in [1, 2]:
        for i in range(10):
            samples.append(
                TelemetrySample(
                    session_id="test_session",
                    lap_number=lap,
                    timestamp_ms=1000 + (lap - 1) * 60000 + i * 1000,
                    distance_m=100.0 * i,
                    speed_kmh=100.0 + i * 5,
                    throttle_pct=80.0,
                    brake_pct=0.0,
                    steering_deg=0.0,
                    gear=4,
                    rpm=7000,
                    fuel_liters=50.0 - lap * 2.0 - i * 0.1,
                )
            )
    return samples


class TestValidateHeaders:
    """Tests for validate_headers function."""

    def test_valid_headers(self) -> None:
        """Test validation passes with all required fields."""
        headers = list(REQUIRED_FIELDS) + ["latitude", "longitude"]
        validate_headers(headers)  # Should not raise

    def test_missing_headers(self) -> None:
        """Test validation fails with missing required fields."""
        headers = ["session_id", "lap_number"]
        with pytest.raises(TelemetryParseError, match="missing required fields"):
            validate_headers(headers)

    def test_empty_headers(self) -> None:
        """Test validation fails with no headers."""
        with pytest.raises(TelemetryParseError, match="empty or missing a header row"):
            validate_headers(None)

    def test_extra_fields_allowed(self) -> None:
        """Test validation passes with extra fields."""
        headers = list(REQUIRED_FIELDS) + ["extra_field_1", "extra_field_2"]
        validate_headers(headers)  # Should not raise


class TestParseSample:
    """Tests for parse_sample function."""

    def test_parse_valid_sample(self, sample_telemetry_row: dict[str, str]) -> None:
        """Test parsing a valid telemetry sample."""
        sample = parse_sample(sample_telemetry_row, 2)
        assert sample.session_id == "test_session_001"
        assert sample.lap_number == 1
        assert sample.timestamp_ms == 1000
        assert sample.distance_m == 100.5
        assert sample.speed_kmh == 120.0
        assert sample.throttle_pct == 85.0
        assert sample.brake_pct == 0.0
        assert sample.steering_deg == 5.0
        assert sample.gear == 4
        assert sample.rpm == 7500
        assert sample.fuel_liters == 45.5
        assert sample.latitude == 40.7128
        assert sample.longitude == -74.0060

    def test_parse_sample_without_gps(self, sample_telemetry_row: dict[str, str]) -> None:
        """Test parsing sample without GPS coordinates."""
        del sample_telemetry_row["latitude"]
        del sample_telemetry_row["longitude"]
        sample = parse_sample(sample_telemetry_row, 2)
        assert sample.latitude is None
        assert sample.longitude is None

    def test_parse_invalid_number(self, sample_telemetry_row: dict[str, str]) -> None:
        """Test parsing fails with invalid numeric value."""
        sample_telemetry_row["speed_kmh"] = "invalid"
        with pytest.raises(TelemetryParseError, match="Invalid telemetry value on row 2"):
            parse_sample(sample_telemetry_row, 2)

    def test_parse_missing_required_field(self, sample_telemetry_row: dict[str, str]) -> None:
        """Test parsing fails with missing required field."""
        del sample_telemetry_row["speed_kmh"]
        with pytest.raises(TelemetryParseError, match="Invalid telemetry value on row 2"):
            parse_sample(sample_telemetry_row, 2)


class TestParseOptionalFloat:
    """Tests for parse_optional_float function."""

    def test_parse_valid_float(self) -> None:
        """Test parsing valid float string."""
        assert parse_optional_float("123.45") == 123.45

    def test_parse_none(self) -> None:
        """Test parsing None returns None."""
        assert parse_optional_float(None) is None

    def test_parse_empty_string(self) -> None:
        """Test parsing empty string returns None."""
        assert parse_optional_float("") is None

    def test_parse_invalid_float(self) -> None:
        """Test parsing invalid float raises ValueError."""
        with pytest.raises(ValueError):
            parse_optional_float("not_a_number")


class TestGroupSamplesByLap:
    """Tests for group_samples_by_lap function."""

    def test_group_samples(self, sample_telemetry_samples: list[TelemetrySample]) -> None:
        """Test grouping samples by lap number."""
        grouped = group_samples_by_lap(sample_telemetry_samples)
        assert len(grouped) == 2
        assert len(grouped[1]) == 10
        assert len(grouped[2]) == 10

    def test_samples_sorted_by_timestamp(
        self, sample_telemetry_samples: list[TelemetrySample]
    ) -> None:
        """Test samples within each lap are sorted by timestamp."""
        grouped = group_samples_by_lap(sample_telemetry_samples)
        for lap_samples in grouped.values():
            timestamps = [s.timestamp_ms for s in lap_samples]
            assert timestamps == sorted(timestamps)

    def test_empty_samples(self) -> None:
        """Test grouping empty sample list."""
        grouped = group_samples_by_lap([])
        assert len(grouped) == 0


class TestSummarizeLap:
    """Tests for summarize_lap function."""

    def test_summarize_valid_lap(self, sample_telemetry_samples: list[TelemetrySample]) -> None:
        """Test summarizing a valid lap."""
        lap_samples = [s for s in sample_telemetry_samples if s.lap_number == 1]
        summary = summarize_lap(lap_samples)
        assert summary.lap_number == 1
        assert summary.duration_seconds == 9.0  # 9 seconds between first and last
        assert summary.sample_count == 10
        assert summary.fuel_used_liters > 0

    def test_summarize_lap_too_few_samples(self) -> None:
        """Test summarizing lap with insufficient samples."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=1,
            timestamp_ms=1000,
            distance_m=0,
            speed_kmh=100,
            throttle_pct=80,
            brake_pct=0,
            steering_deg=0,
            gear=4,
            rpm=7000,
            fuel_liters=50,
        )
        with pytest.raises(TelemetryParseError, match="at least two telemetry samples"):
            summarize_lap([sample])

    def test_fuel_calculation(self) -> None:
        """Test fuel usage calculation."""
        samples = [
            TelemetrySample(
                session_id="test",
                lap_number=1,
                timestamp_ms=1000,
                distance_m=0,
                speed_kmh=100,
                throttle_pct=80,
                brake_pct=0,
                steering_deg=0,
                gear=4,
                rpm=7000,
                fuel_liters=50.0,
            ),
            TelemetrySample(
                session_id="test",
                lap_number=1,
                timestamp_ms=2000,
                distance_m=100,
                speed_kmh=100,
                throttle_pct=80,
                brake_pct=0,
                steering_deg=0,
                gear=4,
                rpm=7000,
                fuel_liters=48.5,
            ),
        ]
        summary = summarize_lap(samples)
        assert summary.fuel_used_liters == 1.5


class TestSummarizeSession:
    """Tests for summarize_session function."""

    def test_summarize_valid_session(
        self, sample_telemetry_samples: list[TelemetrySample]
    ) -> None:
        """Test summarizing a valid session."""
        summary = summarize_session(sample_telemetry_samples)
        assert summary.session_id == "test_session"
        assert summary.total_laps == 2
        assert summary.fastest_lap.lap_number in [1, 2]
        assert len(summary.laps) == 2

    def test_summarize_empty_session(self) -> None:
        """Test summarizing empty session fails."""
        with pytest.raises(TelemetryParseError, match="does not contain any samples"):
            summarize_session([])

    def test_multiple_session_ids(self, sample_telemetry_samples: list[TelemetrySample]) -> None:
        """Test summarizing session with multiple session IDs fails."""
        sample_telemetry_samples[0] = TelemetrySample(
            session_id="different_session",
            lap_number=1,
            timestamp_ms=1000,
            distance_m=0,
            speed_kmh=100,
            throttle_pct=80,
            brake_pct=0,
            steering_deg=0,
            gear=4,
            rpm=7000,
            fuel_liters=50,
        )
        with pytest.raises(TelemetryParseError, match="exactly one session_id"):
            summarize_session(sample_telemetry_samples)

    def test_fastest_lap_detection(self) -> None:
        """Test fastest lap is correctly identified."""
        samples = []
        for lap in [1, 2, 3]:
            duration_ms = 60000 if lap == 2 else 65000  # Lap 2 is fastest
            for i in range(5):
                samples.append(
                    TelemetrySample(
                        session_id="test",
                        lap_number=lap,
                        timestamp_ms=(lap - 1) * 70000 + i * (duration_ms // 4),
                        distance_m=i * 100,
                        speed_kmh=100,
                        throttle_pct=80,
                        brake_pct=0,
                        steering_deg=0,
                        gear=4,
                        rpm=7000,
                        fuel_liters=50 - lap * 2,
                    )
                )
        summary = summarize_session(samples)
        assert summary.fastest_lap.lap_number == 2


class TestLoadTelemetryCsv:
    """Tests for load_telemetry_csv function."""

    def test_load_valid_csv(self, tmp_path: Path) -> None:
        """Test loading a valid CSV file."""
        csv_file = tmp_path / "test.csv"
        with csv_file.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(REQUIRED_FIELDS))
            writer.writeheader()
            writer.writerow(
                {
                    "session_id": "test",
                    "lap_number": "1",
                    "timestamp_ms": "1000",
                    "distance_m": "0",
                    "speed_kmh": "100",
                    "throttle_pct": "80",
                    "brake_pct": "0",
                    "steering_deg": "0",
                    "gear": "4",
                    "rpm": "7000",
                    "fuel_liters": "50",
                }
            )
            writer.writerow(
                {
                    "session_id": "test",
                    "lap_number": "1",
                    "timestamp_ms": "2000",
                    "distance_m": "100",
                    "speed_kmh": "110",
                    "throttle_pct": "85",
                    "brake_pct": "0",
                    "steering_deg": "5",
                    "gear": "5",
                    "rpm": "7500",
                    "fuel_liters": "49.5",
                }
            )

        samples = load_telemetry_csv(csv_file)
        assert len(samples) == 2
        assert samples[0].session_id == "test"
        assert samples[1].speed_kmh == 110

    def test_load_csv_missing_headers(self, tmp_path: Path) -> None:
        """Test loading CSV with missing headers fails."""
        csv_file = tmp_path / "test.csv"
        with csv_file.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["session_id", "lap_number"])
            writer.writeheader()

        with pytest.raises(TelemetryParseError, match="missing required fields"):
            load_telemetry_csv(csv_file)

    def test_load_empty_csv(self, tmp_path: Path) -> None:
        """Test loading empty CSV fails."""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("")

        with pytest.raises(TelemetryParseError, match="empty or missing a header row"):
            load_telemetry_csv(csv_file)

# Made with Bob
