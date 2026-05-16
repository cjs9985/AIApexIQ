"""Tests for insight engine module."""

from __future__ import annotations

import pytest

from backend.insight_engine import (
    BRAKE_DELTA_THRESHOLD_PCT,
    BRAKE_THRESHOLD_PCT,
    SPEED_LOSS_THRESHOLD_KMH,
    STEERING_CORNER_THRESHOLD_DEG,
    THROTTLE_DELTA_THRESHOLD_PCT,
    THROTTLE_THRESHOLD_PCT,
    DrivingInsight,
    compare_lap_to_reference,
    deduplicate_insights,
    detect_corner_speed_loss,
    detect_delayed_throttle,
    detect_early_braking,
    estimate_time_loss,
    find_reference_sample,
    generate_driving_insights,
    lap_duration_seconds,
    severity_from_delta,
)
from backend.telemetry_parser import TelemetrySample


@pytest.fixture
def reference_sample() -> TelemetrySample:
    """Create a reference telemetry sample."""
    return TelemetrySample(
        session_id="test",
        lap_number=1,
        timestamp_ms=1000,
        distance_m=500.0,
        speed_kmh=120.0,
        throttle_pct=80.0,
        brake_pct=10.0,
        steering_deg=5.0,
        gear=4,
        rpm=7000,
        fuel_liters=50.0,
    )


@pytest.fixture
def comparison_sample() -> TelemetrySample:
    """Create a comparison telemetry sample."""
    return TelemetrySample(
        session_id="test",
        lap_number=2,
        timestamp_ms=61000,
        distance_m=500.0,
        speed_kmh=115.0,
        throttle_pct=70.0,
        brake_pct=30.0,
        steering_deg=5.0,
        gear=4,
        rpm=6800,
        fuel_liters=48.0,
    )


class TestSeverityFromDelta:
    """Tests for severity_from_delta function."""

    def test_high_severity(self) -> None:
        """Test high severity classification."""
        assert severity_from_delta(60.0, moderate=30, high=55) == "high"

    def test_medium_severity(self) -> None:
        """Test medium severity classification."""
        assert severity_from_delta(40.0, moderate=30, high=55) == "medium"

    def test_low_severity(self) -> None:
        """Test low severity classification."""
        assert severity_from_delta(20.0, moderate=30, high=55) == "low"

    def test_boundary_high(self) -> None:
        """Test boundary at high threshold."""
        assert severity_from_delta(55.0, moderate=30, high=55) == "high"

    def test_boundary_medium(self) -> None:
        """Test boundary at medium threshold."""
        assert severity_from_delta(30.0, moderate=30, high=55) == "medium"


class TestEstimateTimeLoss:
    """Tests for estimate_time_loss function."""

    def test_positive_delta(self) -> None:
        """Test time loss estimation with positive delta."""
        result = estimate_time_loss(50.0, scale=0.01)
        assert result == 0.5

    def test_zero_delta(self) -> None:
        """Test time loss estimation with zero delta."""
        result = estimate_time_loss(0.0, scale=0.01)
        assert result == 0.01  # Minimum value

    def test_small_delta(self) -> None:
        """Test time loss estimation with small delta."""
        result = estimate_time_loss(0.5, scale=0.01)
        assert result == 0.01  # Minimum value

    def test_rounding(self) -> None:
        """Test time loss is rounded to 2 decimals."""
        result = estimate_time_loss(33.333, scale=0.01)
        assert result == 0.33


class TestLapDurationSeconds:
    """Tests for lap_duration_seconds function."""

    def test_lap_duration(self) -> None:
        """Test lap duration calculation."""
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
                fuel_liters=50,
            ),
            TelemetrySample(
                session_id="test",
                lap_number=1,
                timestamp_ms=61000,
                distance_m=1000,
                speed_kmh=100,
                throttle_pct=80,
                brake_pct=0,
                steering_deg=0,
                gear=4,
                rpm=7000,
                fuel_liters=48,
            ),
        ]
        assert lap_duration_seconds(samples) == 60.0


class TestFindReferenceSample:
    """Tests for find_reference_sample function."""

    def test_find_exact_match(self, reference_sample: TelemetrySample) -> None:
        """Test finding exact distance match."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=2,
            timestamp_ms=61000,
            distance_m=500.0,
            speed_kmh=110,
            throttle_pct=75,
            brake_pct=15,
            steering_deg=8,
            gear=4,
            rpm=6900,
            fuel_liters=48,
        )
        result = find_reference_sample(sample, [reference_sample])
        assert result == reference_sample

    def test_find_closest_match(self, reference_sample: TelemetrySample) -> None:
        """Test finding closest distance match within tolerance."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=2,
            timestamp_ms=61000,
            distance_m=500.5,  # Within 1m tolerance
            speed_kmh=110,
            throttle_pct=75,
            brake_pct=15,
            steering_deg=8,
            gear=4,
            rpm=6900,
            fuel_liters=48,
        )
        result = find_reference_sample(sample, [reference_sample])
        assert result == reference_sample

    def test_no_match_outside_tolerance(self, reference_sample: TelemetrySample) -> None:
        """Test no match when distance is outside tolerance."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=2,
            timestamp_ms=61000,
            distance_m=510.0,  # More than 1m away
            speed_kmh=110,
            throttle_pct=75,
            brake_pct=15,
            steering_deg=8,
            gear=4,
            rpm=6900,
            fuel_liters=48,
        )
        result = find_reference_sample(sample, [reference_sample])
        assert result is None


class TestDetectEarlyBraking:
    """Tests for detect_early_braking function."""

    def test_detect_early_braking(
        self, reference_sample: TelemetrySample, comparison_sample: TelemetrySample
    ) -> None:
        """Test detection of early braking."""
        insights = detect_early_braking(comparison_sample, reference_sample)
        assert len(insights) == 1
        assert insights[0].insight_type == "early_braking"
        assert insights[0].lap_number == 2

    def test_no_early_braking_below_threshold(self, reference_sample: TelemetrySample) -> None:
        """Test no detection when brake is below threshold."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=2,
            timestamp_ms=61000,
            distance_m=500.0,
            speed_kmh=115,
            throttle_pct=70,
            brake_pct=20.0,  # Below BRAKE_THRESHOLD_PCT
            steering_deg=5,
            gear=4,
            rpm=6800,
            fuel_liters=48,
        )
        insights = detect_early_braking(sample, reference_sample)
        assert len(insights) == 0

    def test_no_early_braking_small_delta(self, reference_sample: TelemetrySample) -> None:
        """Test no detection when delta is too small."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=2,
            timestamp_ms=61000,
            distance_m=500.0,
            speed_kmh=115,
            throttle_pct=70,
            brake_pct=15.0,  # Small delta from reference
            steering_deg=5,
            gear=4,
            rpm=6800,
            fuel_liters=48,
        )
        insights = detect_early_braking(sample, reference_sample)
        assert len(insights) == 0


class TestDetectDelayedThrottle:
    """Tests for detect_delayed_throttle function."""

    def test_detect_delayed_throttle(
        self, reference_sample: TelemetrySample, comparison_sample: TelemetrySample
    ) -> None:
        """Test detection of delayed throttle."""
        insights = detect_delayed_throttle(comparison_sample, reference_sample)
        assert len(insights) == 1
        assert insights[0].insight_type == "delayed_throttle"
        assert insights[0].lap_number == 2

    def test_no_delayed_throttle_below_threshold(
        self, comparison_sample: TelemetrySample
    ) -> None:
        """Test no detection when reference throttle is below threshold."""
        reference = TelemetrySample(
            session_id="test",
            lap_number=1,
            timestamp_ms=1000,
            distance_m=500.0,
            speed_kmh=120,
            throttle_pct=60.0,  # Below THROTTLE_THRESHOLD_PCT
            brake_pct=10,
            steering_deg=5,
            gear=4,
            rpm=7000,
            fuel_liters=50,
        )
        insights = detect_delayed_throttle(comparison_sample, reference)
        assert len(insights) == 0

    def test_no_delayed_throttle_small_delta(self, reference_sample: TelemetrySample) -> None:
        """Test no detection when delta is too small."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=2,
            timestamp_ms=61000,
            distance_m=500.0,
            speed_kmh=115,
            throttle_pct=75.0,  # Small delta from reference
            brake_pct=30,
            steering_deg=5,
            gear=4,
            rpm=6800,
            fuel_liters=48,
        )
        insights = detect_delayed_throttle(sample, reference_sample)
        assert len(insights) == 0


class TestDetectCornerSpeedLoss:
    """Tests for detect_corner_speed_loss function."""

    def test_detect_corner_speed_loss(
        self, reference_sample: TelemetrySample, comparison_sample: TelemetrySample
    ) -> None:
        """Test detection of corner speed loss."""
        insights = detect_corner_speed_loss(comparison_sample, reference_sample)
        assert len(insights) == 1
        assert insights[0].insight_type == "corner_speed_loss"
        assert insights[0].lap_number == 2

    def test_no_speed_loss_not_cornering(self, reference_sample: TelemetrySample) -> None:
        """Test no detection when not cornering."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=2,
            timestamp_ms=61000,
            distance_m=500.0,
            speed_kmh=110.0,  # Lower speed
            throttle_pct=70,
            brake_pct=30,
            steering_deg=5.0,  # Below STEERING_CORNER_THRESHOLD_DEG
            gear=4,
            rpm=6800,
            fuel_liters=48,
        )
        reference = TelemetrySample(
            session_id="test",
            lap_number=1,
            timestamp_ms=1000,
            distance_m=500.0,
            speed_kmh=120,
            throttle_pct=80,
            brake_pct=10,
            steering_deg=5.0,  # Below threshold
            gear=4,
            rpm=7000,
            fuel_liters=50,
        )
        insights = detect_corner_speed_loss(sample, reference)
        assert len(insights) == 0

    def test_no_speed_loss_below_threshold(self, reference_sample: TelemetrySample) -> None:
        """Test no detection when speed loss is below threshold."""
        sample = TelemetrySample(
            session_id="test",
            lap_number=2,
            timestamp_ms=61000,
            distance_m=500.0,
            speed_kmh=118.0,  # Only 2 km/h slower
            throttle_pct=70,
            brake_pct=30,
            steering_deg=15.0,  # Cornering
            gear=4,
            rpm=6800,
            fuel_liters=48,
        )
        insights = detect_corner_speed_loss(sample, reference_sample)
        assert len(insights) == 0


class TestDeduplicateInsights:
    """Tests for deduplicate_insights function."""

    def test_deduplicate_same_type(self) -> None:
        """Test deduplication keeps strongest insight per type."""
        insights = [
            DrivingInsight(
                lap_number=1,
                insight_type="early_braking",
                distance_m=500,
                severity="low",
                time_loss_estimate_seconds=0.1,
                message="Test 1",
            ),
            DrivingInsight(
                lap_number=1,
                insight_type="early_braking",
                distance_m=600,
                severity="high",
                time_loss_estimate_seconds=0.5,
                message="Test 2",
            ),
        ]
        result = deduplicate_insights(insights)
        assert len(result) == 1
        assert result[0].time_loss_estimate_seconds == 0.5

    def test_keep_different_types(self) -> None:
        """Test different insight types are kept."""
        insights = [
            DrivingInsight(
                lap_number=1,
                insight_type="early_braking",
                distance_m=500,
                severity="low",
                time_loss_estimate_seconds=0.1,
                message="Test 1",
            ),
            DrivingInsight(
                lap_number=1,
                insight_type="delayed_throttle",
                distance_m=600,
                severity="high",
                time_loss_estimate_seconds=0.5,
                message="Test 2",
            ),
        ]
        result = deduplicate_insights(insights)
        assert len(result) == 2

    def test_sorting(self) -> None:
        """Test insights are sorted by lap number and time loss."""
        insights = [
            DrivingInsight(
                lap_number=2,
                insight_type="early_braking",
                distance_m=500,
                severity="low",
                time_loss_estimate_seconds=0.1,
                message="Test 1",
            ),
            DrivingInsight(
                lap_number=1,
                insight_type="delayed_throttle",
                distance_m=600,
                severity="high",
                time_loss_estimate_seconds=0.5,
                message="Test 2",
            ),
        ]
        result = deduplicate_insights(insights)
        assert result[0].lap_number == 1
        assert result[1].lap_number == 2


class TestGenerateDrivingInsights:
    """Tests for generate_driving_insights function."""

    def test_generate_insights_multiple_laps(self) -> None:
        """Test generating insights from multiple laps."""
        samples = []
        for lap in [1, 2]:
            for i in range(5):
                samples.append(
                    TelemetrySample(
                        session_id="test",
                        lap_number=lap,
                        timestamp_ms=1000 + (lap - 1) * 60000 + i * 1000,
                        distance_m=i * 100.0,
                        speed_kmh=100.0 if lap == 1 else 95.0,  # Lap 2 slower
                        throttle_pct=80.0 if lap == 1 else 70.0,  # Lap 2 delayed
                        brake_pct=10.0 if lap == 1 else 30.0,  # Lap 2 early braking
                        steering_deg=15.0,  # Cornering
                        gear=4,
                        rpm=7000,
                        fuel_liters=50.0 - lap * 2.0,
                    )
                )
        
        insights = generate_driving_insights(samples)
        assert len(insights) > 0
        assert all(insight.lap_number == 2 for insight in insights)

    def test_no_insights_for_reference_lap(self) -> None:
        """Test no insights generated for the reference (fastest) lap."""
        samples = []
        for lap in [1, 2]:
            for i in range(5):
                samples.append(
                    TelemetrySample(
                        session_id="test",
                        lap_number=lap,
                        timestamp_ms=1000 + (lap - 1) * 60000 + i * 1000,
                        distance_m=i * 100.0,
                        speed_kmh=100.0,
                        throttle_pct=80.0,
                        brake_pct=10.0,
                        steering_deg=5.0,
                        gear=4,
                        rpm=7000,
                        fuel_liters=50.0 - lap * 2.0,
                    )
                )
        
        insights = generate_driving_insights(samples)
        # Should have no insights since laps are identical
        assert len(insights) == 0

# Made with Bob
