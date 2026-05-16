"""Tests for fuel strategy module."""

from __future__ import annotations

import pytest

from backend.fuel_strategy import (
    DEFAULT_PIT_SERVICE_LAP_BUFFER,
    DEFAULT_SAFETY_MARGIN_LITERS,
    FuelStrategy,
    FuelStrategyError,
    build_recommendation,
    calculate_average_fuel_per_lap,
    calculate_fuel_strategy,
    calculate_pit_window,
)
from backend.telemetry_parser import LapSummary, SessionSummary


@pytest.fixture
def sample_laps() -> list[LapSummary]:
    """Create sample lap summaries."""
    return [
        LapSummary(
            lap_number=1,
            start_timestamp_ms=1000,
            end_timestamp_ms=61000,
            duration_seconds=60.0,
            average_speed_kmh=120.0,
            min_speed_kmh=80.0,
            max_speed_kmh=180.0,
            fuel_start_liters=50.0,
            fuel_end_liters=48.0,
            fuel_used_liters=2.0,
            sample_count=100,
        ),
        LapSummary(
            lap_number=2,
            start_timestamp_ms=61000,
            end_timestamp_ms=121000,
            duration_seconds=60.0,
            average_speed_kmh=118.0,
            min_speed_kmh=78.0,
            max_speed_kmh=175.0,
            fuel_start_liters=48.0,
            fuel_end_liters=46.0,
            fuel_used_liters=2.0,
            sample_count=100,
        ),
        LapSummary(
            lap_number=3,
            start_timestamp_ms=121000,
            end_timestamp_ms=181000,
            duration_seconds=60.0,
            average_speed_kmh=119.0,
            min_speed_kmh=79.0,
            max_speed_kmh=177.0,
            fuel_start_liters=46.0,
            fuel_end_liters=44.0,
            fuel_used_liters=2.0,
            sample_count=100,
        ),
    ]


@pytest.fixture
def sample_session(sample_laps: list[LapSummary]) -> SessionSummary:
    """Create a sample session summary."""
    return SessionSummary(
        session_id="test_session",
        total_laps=3,
        fastest_lap=sample_laps[0],
        laps=sample_laps,
    )


class TestCalculateAverageFuelPerLap:
    """Tests for calculate_average_fuel_per_lap function."""

    def test_calculate_average(self, sample_session: SessionSummary) -> None:
        """Test calculating average fuel per lap."""
        avg = calculate_average_fuel_per_lap(sample_session)
        assert avg == 2.0

    def test_no_fuel_data(self) -> None:
        """Test error when no fuel usage data available."""
        laps = [
            LapSummary(
                lap_number=1,
                start_timestamp_ms=1000,
                end_timestamp_ms=61000,
                duration_seconds=60.0,
                average_speed_kmh=120.0,
                min_speed_kmh=80.0,
                max_speed_kmh=180.0,
                fuel_start_liters=50.0,
                fuel_end_liters=50.0,
                fuel_used_liters=0.0,
                sample_count=100,
            )
        ]
        session = SessionSummary(
            session_id="test",
            total_laps=1,
            fastest_lap=laps[0],
            laps=laps,
        )
        with pytest.raises(FuelStrategyError, match="without fuel usage data"):
            calculate_average_fuel_per_lap(session)

    def test_varying_fuel_usage(self) -> None:
        """Test average with varying fuel usage."""
        laps = [
            LapSummary(
                lap_number=i,
                start_timestamp_ms=1000 + (i - 1) * 60000,
                end_timestamp_ms=1000 + i * 60000,
                duration_seconds=60.0,
                average_speed_kmh=120.0,
                min_speed_kmh=80.0,
                max_speed_kmh=180.0,
                fuel_start_liters=50.0 - (i - 1) * fuel_used,
                fuel_end_liters=50.0 - i * fuel_used,
                fuel_used_liters=fuel_used,
                sample_count=100,
            )
            for i, fuel_used in enumerate([1.5, 2.0, 2.5], start=1)
        ]
        session = SessionSummary(
            session_id="test",
            total_laps=3,
            fastest_lap=laps[0],
            laps=laps,
        )
        avg = calculate_average_fuel_per_lap(session)
        assert avg == 2.0  # (1.5 + 2.0 + 2.5) / 3


class TestCalculatePitWindow:
    """Tests for calculate_pit_window function."""

    def test_can_finish_no_pit_window(self) -> None:
        """Test no pit window when can finish."""
        start, end = calculate_pit_window(
            completed_laps=3,
            estimated_laps_remaining=20.0,
            target_race_laps=20,
            can_finish=True,
        )
        assert start is None
        assert end is None

    def test_pit_window_calculation(self) -> None:
        """Test pit window calculation when fuel is needed."""
        start, end = calculate_pit_window(
            completed_laps=3,
            estimated_laps_remaining=5.0,
            target_race_laps=20,
            can_finish=False,
        )
        assert start is not None
        assert end is not None
        assert start <= end
        assert start > 3  # After completed laps

    def test_pit_window_with_buffer(self) -> None:
        """Test pit window respects service lap buffer."""
        start, end = calculate_pit_window(
            completed_laps=5,
            estimated_laps_remaining=10.0,
            target_race_laps=20,
            can_finish=False,
        )
        # End should be before running out of fuel
        assert end is not None
        assert start is not None
        assert end <= 5 + int(10.0) - DEFAULT_PIT_SERVICE_LAP_BUFFER
        assert start <= end


class TestBuildRecommendation:
    """Tests for build_recommendation function."""

    def test_recommendation_can_finish(self) -> None:
        """Test recommendation when can finish."""
        rec = build_recommendation(
            can_finish=True,
            fuel_delta_liters=5.0,
            recommended_refuel_liters=0.0,
            pit_window_start_lap=None,
            pit_window_end_lap=None,
        )
        assert "No pit stop required" in rec
        assert "5.00L" in rec

    def test_recommendation_needs_pit(self) -> None:
        """Test recommendation when pit is needed."""
        rec = build_recommendation(
            can_finish=False,
            fuel_delta_liters=-3.0,
            recommended_refuel_liters=3.0,
            pit_window_start_lap=8,
            pit_window_end_lap=10,
        )
        assert "Pit between laps 8-10" in rec
        assert "3.00L" in rec

    def test_recommendation_no_window(self) -> None:
        """Test recommendation when pit window not calculated."""
        rec = build_recommendation(
            can_finish=False,
            fuel_delta_liters=-3.0,
            recommended_refuel_liters=3.0,
            pit_window_start_lap=None,
            pit_window_end_lap=None,
        )
        assert "Refuel at least 3.00L" in rec


class TestCalculateFuelStrategy:
    """Tests for calculate_fuel_strategy function."""

    def test_can_finish_strategy(self, sample_session: SessionSummary) -> None:
        """Test strategy when can finish race."""
        strategy = calculate_fuel_strategy(
            sample_session,
            target_race_laps=20,
            safety_margin_liters=1.5,
        )
        assert strategy.average_fuel_per_lap == 2.0
        assert strategy.current_fuel_liters == 44.0
        assert strategy.completed_laps == 3
        assert strategy.target_race_laps == 20
        assert strategy.laps_to_finish == 17
        assert strategy.can_finish is True
        assert strategy.recommended_refuel_liters == 0.0
        assert "No pit stop required" in strategy.recommendation

    def test_needs_refuel_strategy(self, sample_session: SessionSummary) -> None:
        """Test strategy when refuel is needed."""
        # Modify last lap to have less fuel
        low_fuel_laps = sample_session.laps.copy()
        low_fuel_laps[-1] = LapSummary(
            lap_number=3,
            start_timestamp_ms=121000,
            end_timestamp_ms=181000,
            duration_seconds=60.0,
            average_speed_kmh=119.0,
            min_speed_kmh=79.0,
            max_speed_kmh=177.0,
            fuel_start_liters=6.0,
            fuel_end_liters=4.0,
            fuel_used_liters=2.0,
            sample_count=100,
        )
        low_fuel_session = SessionSummary(
            session_id="test_session",
            total_laps=3,
            fastest_lap=low_fuel_laps[0],
            laps=low_fuel_laps,
        )

        strategy = calculate_fuel_strategy(
            low_fuel_session,
            target_race_laps=20,
            safety_margin_liters=1.5,
        )
        assert strategy.can_finish is False
        assert strategy.recommended_refuel_liters > 0
        assert strategy.pit_window_start_lap is not None
        assert strategy.pit_window_end_lap is not None

    def test_custom_safety_margin(self, sample_session: SessionSummary) -> None:
        """Test strategy with custom safety margin."""
        strategy = calculate_fuel_strategy(
            sample_session,
            target_race_laps=20,
            safety_margin_liters=3.0,
        )
        assert strategy.safety_margin_liters == 3.0

    def test_invalid_target_laps(self, sample_session: SessionSummary) -> None:
        """Test error when target laps <= completed laps."""
        with pytest.raises(FuelStrategyError, match="greater than completed laps"):
            calculate_fuel_strategy(
                sample_session,
                target_race_laps=3,
                safety_margin_liters=1.5,
            )

    def test_negative_safety_margin(self, sample_session: SessionSummary) -> None:
        """Test error with negative safety margin."""
        with pytest.raises(FuelStrategyError, match="cannot be negative"):
            calculate_fuel_strategy(
                sample_session,
                target_race_laps=20,
                safety_margin_liters=-1.0,
            )

    def test_fuel_delta_calculation(self, sample_session: SessionSummary) -> None:
        """Test fuel delta is calculated correctly."""
        strategy = calculate_fuel_strategy(
            sample_session,
            target_race_laps=20,
            safety_margin_liters=1.5,
        )
        expected_needed = (2.0 * 17) + 1.5  # avg_fuel * laps_to_finish + safety
        expected_delta = 44.0 - expected_needed
        assert strategy.fuel_delta_liters == pytest.approx(expected_delta)

    def test_estimated_laps_remaining(self, sample_session: SessionSummary) -> None:
        """Test estimated laps remaining calculation."""
        strategy = calculate_fuel_strategy(
            sample_session,
            target_race_laps=20,
            safety_margin_liters=1.5,
        )
        expected_laps = 44.0 / 2.0  # current_fuel / avg_fuel_per_lap
        assert strategy.estimated_laps_remaining == pytest.approx(expected_laps)

    def test_status_messages(self, sample_session: SessionSummary) -> None:
        """Test status messages are set correctly."""
        strategy_ok = calculate_fuel_strategy(
            sample_session,
            target_race_laps=20,
            safety_margin_liters=1.5,
        )
        assert "Can finish" in strategy_ok.status

        # Create low fuel scenario
        low_fuel_laps = [
            LapSummary(
                lap_number=i,
                start_timestamp_ms=1000 + (i - 1) * 60000,
                end_timestamp_ms=1000 + i * 60000,
                duration_seconds=60.0,
                average_speed_kmh=120.0,
                min_speed_kmh=80.0,
                max_speed_kmh=180.0,
                fuel_start_liters=10.0 - (i - 1) * 2.0,
                fuel_end_liters=10.0 - i * 2.0,
                fuel_used_liters=2.0,
                sample_count=100,
            )
            for i in range(1, 4)
        ]
        low_fuel_session = SessionSummary(
            session_id="test",
            total_laps=3,
            fastest_lap=low_fuel_laps[0],
            laps=low_fuel_laps,
        )
        strategy_low = calculate_fuel_strategy(
            low_fuel_session,
            target_race_laps=20,
            safety_margin_liters=1.5,
        )
        assert "Pit stop" in strategy_low.status or "fuel saving" in strategy_low.status


class TestFuelStrategyDataclass:
    """Tests for FuelStrategy dataclass."""

    def test_fuel_strategy_immutable(self) -> None:
        """Test FuelStrategy is immutable (frozen)."""
        strategy = FuelStrategy(
            average_fuel_per_lap=2.0,
            current_fuel_liters=44.0,
            estimated_laps_remaining=22.0,
            completed_laps=3,
            target_race_laps=20,
            laps_to_finish=17,
            fuel_needed_to_finish_liters=35.5,
            safety_margin_liters=1.5,
            fuel_delta_liters=8.5,
            can_finish=True,
            recommended_refuel_liters=0.0,
            pit_window_start_lap=None,
            pit_window_end_lap=None,
            status="Can finish",
            recommendation="No pit stop required",
        )
        with pytest.raises(AttributeError):
            strategy.can_finish = False  # type: ignore

# Made with Bob
