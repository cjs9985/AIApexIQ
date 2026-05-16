from __future__ import annotations

from dataclasses import dataclass

from backend.telemetry_parser import TelemetrySample, group_samples_by_lap


BRAKE_THRESHOLD_PCT = 25.0
BRAKE_DELTA_THRESHOLD_PCT = 10.0
THROTTLE_THRESHOLD_PCT = 65.0
THROTTLE_DELTA_THRESHOLD_PCT = 8.0
STEERING_CORNER_THRESHOLD_DEG = 10.0
SPEED_LOSS_THRESHOLD_KMH = 6.0
DISTANCE_TOLERANCE_M = 1.0


@dataclass(frozen=True)
class DrivingInsight:
    lap_number: int
    insight_type: str
    distance_m: float
    severity: str
    time_loss_estimate_seconds: float
    message: str


def generate_driving_insights(samples: list[TelemetrySample]) -> list[DrivingInsight]:
    grouped_laps = group_samples_by_lap(samples)
    reference_lap_number = min(
        grouped_laps,
        key=lambda lap_number: lap_duration_seconds(grouped_laps[lap_number]),
    )
    reference_lap = grouped_laps[reference_lap_number]

    insights: list[DrivingInsight] = []
    for lap_number, lap_samples in sorted(grouped_laps.items()):
        if lap_number == reference_lap_number:
            continue

        insights.extend(compare_lap_to_reference(lap_samples, reference_lap))

    return insights


def compare_lap_to_reference(
    lap_samples: list[TelemetrySample],
    reference_samples: list[TelemetrySample],
) -> list[DrivingInsight]:
    insights: list[DrivingInsight] = []

    for sample in lap_samples:
        reference = find_reference_sample(sample, reference_samples)
        if reference is None:
            continue

        insights.extend(detect_early_braking(sample, reference))
        insights.extend(detect_delayed_throttle(sample, reference))
        insights.extend(detect_corner_speed_loss(sample, reference))

    return deduplicate_insights(insights)


def find_reference_sample(
    sample: TelemetrySample,
    reference_samples: list[TelemetrySample],
) -> TelemetrySample | None:
    closest = min(
        reference_samples,
        key=lambda reference: abs(reference.distance_m - sample.distance_m),
    )
    if abs(closest.distance_m - sample.distance_m) > DISTANCE_TOLERANCE_M:
        return None
    return closest


def detect_early_braking(
    sample: TelemetrySample,
    reference: TelemetrySample,
) -> list[DrivingInsight]:
    brake_delta = sample.brake_pct - reference.brake_pct
    if sample.brake_pct <= BRAKE_THRESHOLD_PCT or brake_delta < BRAKE_DELTA_THRESHOLD_PCT:
        return []

    return [
        DrivingInsight(
            lap_number=sample.lap_number,
            insight_type="early_braking",
            distance_m=sample.distance_m,
            severity=severity_from_delta(brake_delta, moderate=30, high=55),
            time_loss_estimate_seconds=estimate_time_loss(brake_delta, scale=0.004),
            message=(
                f"Lap {sample.lap_number}: braking is heavier or earlier near "
                f"{sample.distance_m:.0f}m. Brake input is {sample.brake_pct:.0f}% "
                f"while the reference lap is {reference.brake_pct:.0f}%."
            ),
        )
    ]


def detect_delayed_throttle(
    sample: TelemetrySample,
    reference: TelemetrySample,
) -> list[DrivingInsight]:
    throttle_delta = reference.throttle_pct - sample.throttle_pct
    if (
        reference.throttle_pct < THROTTLE_THRESHOLD_PCT
        or throttle_delta < THROTTLE_DELTA_THRESHOLD_PCT
    ):
        return []

    return [
        DrivingInsight(
            lap_number=sample.lap_number,
            insight_type="delayed_throttle",
            distance_m=sample.distance_m,
            severity=severity_from_delta(throttle_delta, moderate=20, high=45),
            time_loss_estimate_seconds=estimate_time_loss(throttle_delta, scale=0.003),
            message=(
                f"Lap {sample.lap_number}: throttle is delayed near "
                f"{sample.distance_m:.0f}m. You are at {sample.throttle_pct:.0f}% "
                f"while the reference lap is already at {reference.throttle_pct:.0f}%."
            ),
        )
    ]


def detect_corner_speed_loss(
    sample: TelemetrySample,
    reference: TelemetrySample,
) -> list[DrivingInsight]:
    is_cornering = (
        abs(sample.steering_deg) >= STEERING_CORNER_THRESHOLD_DEG
        or abs(reference.steering_deg) >= STEERING_CORNER_THRESHOLD_DEG
    )
    speed_delta = reference.speed_kmh - sample.speed_kmh
    if not is_cornering or speed_delta < SPEED_LOSS_THRESHOLD_KMH:
        return []

    return [
        DrivingInsight(
            lap_number=sample.lap_number,
            insight_type="corner_speed_loss",
            distance_m=sample.distance_m,
            severity=severity_from_delta(speed_delta, moderate=8, high=14),
            time_loss_estimate_seconds=estimate_time_loss(speed_delta, scale=0.01),
            message=(
                f"Lap {sample.lap_number}: corner speed is lower near "
                f"{sample.distance_m:.0f}m. Minimum speed opportunity is about "
                f"{speed_delta:.1f} km/h compared with the reference lap."
            ),
        )
    ]


def deduplicate_insights(insights: list[DrivingInsight]) -> list[DrivingInsight]:
    strongest_by_type: dict[tuple[int, str], DrivingInsight] = {}
    for insight in insights:
        key = (insight.lap_number, insight.insight_type)
        current = strongest_by_type.get(key)
        if current is None or insight.time_loss_estimate_seconds > current.time_loss_estimate_seconds:
            strongest_by_type[key] = insight

    return sorted(
        strongest_by_type.values(),
        key=lambda insight: (insight.lap_number, -insight.time_loss_estimate_seconds),
    )


def lap_duration_seconds(samples: list[TelemetrySample]) -> float:
    return (samples[-1].timestamp_ms - samples[0].timestamp_ms) / 1000


def severity_from_delta(delta: float, moderate: float, high: float) -> str:
    if delta >= high:
        return "high"
    if delta >= moderate:
        return "medium"
    return "low"


def estimate_time_loss(delta: float, scale: float) -> float:
    return round(max(0.01, delta * scale), 2)


def format_driving_insights(insights: list[DrivingInsight]) -> str:
    if not insights:
        return "No major driving insights detected."

    lines = ["Driving insights:"]
    for insight in insights:
        lines.append(
            f"- [{insight.severity}] {insight.message} "
            f"Estimated loss: {insight.time_loss_estimate_seconds:.2f}s."
        )

    return "\n".join(lines)
