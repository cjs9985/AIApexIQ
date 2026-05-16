from __future__ import annotations

from dataclasses import dataclass

from backend.telemetry_parser import SessionSummary


DEFAULT_SAFETY_MARGIN_LITERS = 1.5
DEFAULT_PIT_SERVICE_LAP_BUFFER = 1


@dataclass(frozen=True)
class FuelStrategy:
    average_fuel_per_lap: float
    current_fuel_liters: float
    estimated_laps_remaining: float
    completed_laps: int
    target_race_laps: int
    laps_to_finish: int
    fuel_needed_to_finish_liters: float
    safety_margin_liters: float
    fuel_delta_liters: float
    can_finish: bool
    recommended_refuel_liters: float
    pit_window_start_lap: int | None
    pit_window_end_lap: int | None
    status: str
    recommendation: str


class FuelStrategyError(ValueError):
    """Raised when fuel strategy cannot be calculated."""


def calculate_fuel_strategy(
    summary: SessionSummary,
    target_race_laps: int,
    safety_margin_liters: float = DEFAULT_SAFETY_MARGIN_LITERS,
) -> FuelStrategy:
    if target_race_laps <= summary.total_laps:
        raise FuelStrategyError("target_race_laps must be greater than completed laps.")
    if safety_margin_liters < 0:
        raise FuelStrategyError("safety_margin_liters cannot be negative.")

    average_fuel_per_lap = calculate_average_fuel_per_lap(summary)
    current_fuel_liters = summary.laps[-1].fuel_end_liters
    laps_to_finish = target_race_laps - summary.total_laps
    fuel_needed_to_finish = (average_fuel_per_lap * laps_to_finish) + safety_margin_liters
    fuel_delta = current_fuel_liters - fuel_needed_to_finish
    can_finish = fuel_delta >= 0
    estimated_laps_remaining = current_fuel_liters / average_fuel_per_lap

    recommended_refuel = 0.0 if can_finish else abs(fuel_delta)
    pit_window_start, pit_window_end = calculate_pit_window(
        summary.total_laps,
        estimated_laps_remaining,
        target_race_laps,
        can_finish,
    )

    status = (
        "Can finish with current fuel"
        if can_finish
        else "Pit stop or fuel saving required"
    )
    recommendation = build_recommendation(
        can_finish=can_finish,
        fuel_delta_liters=fuel_delta,
        recommended_refuel_liters=recommended_refuel,
        pit_window_start_lap=pit_window_start,
        pit_window_end_lap=pit_window_end,
    )

    return FuelStrategy(
        average_fuel_per_lap=average_fuel_per_lap,
        current_fuel_liters=current_fuel_liters,
        estimated_laps_remaining=estimated_laps_remaining,
        completed_laps=summary.total_laps,
        target_race_laps=target_race_laps,
        laps_to_finish=laps_to_finish,
        fuel_needed_to_finish_liters=fuel_needed_to_finish,
        safety_margin_liters=safety_margin_liters,
        fuel_delta_liters=fuel_delta,
        can_finish=can_finish,
        recommended_refuel_liters=recommended_refuel,
        pit_window_start_lap=pit_window_start,
        pit_window_end_lap=pit_window_end,
        status=status,
        recommendation=recommendation,
    )


def calculate_average_fuel_per_lap(summary: SessionSummary) -> float:
    fuel_used_values = [lap.fuel_used_liters for lap in summary.laps if lap.fuel_used_liters > 0]
    if not fuel_used_values:
        raise FuelStrategyError("Cannot calculate fuel strategy without fuel usage data.")

    return sum(fuel_used_values) / len(fuel_used_values)


def calculate_pit_window(
    completed_laps: int,
    estimated_laps_remaining: float,
    target_race_laps: int,
    can_finish: bool,
) -> tuple[int | None, int | None]:
    if can_finish:
        return None, None

    last_safe_lap = int(completed_laps + estimated_laps_remaining) - DEFAULT_PIT_SERVICE_LAP_BUFFER
    pit_window_end = max(completed_laps + 1, min(last_safe_lap, target_race_laps - 1))
    pit_window_start = max(completed_laps + 1, pit_window_end - 2)
    return pit_window_start, pit_window_end


def build_recommendation(
    can_finish: bool,
    fuel_delta_liters: float,
    recommended_refuel_liters: float,
    pit_window_start_lap: int | None,
    pit_window_end_lap: int | None,
) -> str:
    if can_finish:
        return (
            f"No pit stop required for fuel. Expected reserve is "
            f"{fuel_delta_liters:.2f}L after the safety margin."
        )

    if pit_window_start_lap is None or pit_window_end_lap is None:
        return f"Refuel at least {recommended_refuel_liters:.2f}L before continuing."

    return (
        f"Pit between laps {pit_window_start_lap}-{pit_window_end_lap} "
        f"and refuel at least {recommended_refuel_liters:.2f}L."
    )


def format_fuel_strategy(strategy: FuelStrategy) -> str:
    lines = [
        "Fuel strategy:",
        f"Average fuel per lap: {strategy.average_fuel_per_lap:.2f}L",
        f"Current fuel: {strategy.current_fuel_liters:.2f}L",
        f"Estimated laps remaining: {strategy.estimated_laps_remaining:.2f}",
        f"Target race distance: {strategy.target_race_laps} laps",
        f"Laps to finish: {strategy.laps_to_finish}",
        f"Fuel needed to finish: {strategy.fuel_needed_to_finish_liters:.2f}L",
        f"Safety margin: {strategy.safety_margin_liters:.2f}L",
        f"Status: {strategy.status}",
        f"Recommended action: {strategy.recommendation}",
    ]

    return "\n".join(lines)
