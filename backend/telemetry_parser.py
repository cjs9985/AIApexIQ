from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))


REQUIRED_FIELDS = {
    "session_id",
    "lap_number",
    "timestamp_ms",
    "distance_m",
    "speed_kmh",
    "throttle_pct",
    "brake_pct",
    "steering_deg",
    "gear",
    "rpm",
    "fuel_liters",
}


@dataclass(frozen=True)
class TelemetrySample:
    session_id: str
    lap_number: int
    timestamp_ms: int
    distance_m: float
    speed_kmh: float
    throttle_pct: float
    brake_pct: float
    steering_deg: float
    gear: int
    rpm: int
    fuel_liters: float
    latitude: float | None = None
    longitude: float | None = None


@dataclass(frozen=True)
class LapSummary:
    lap_number: int
    start_timestamp_ms: int
    end_timestamp_ms: int
    duration_seconds: float
    average_speed_kmh: float
    min_speed_kmh: float
    max_speed_kmh: float
    fuel_start_liters: float
    fuel_end_liters: float
    fuel_used_liters: float
    sample_count: int


@dataclass(frozen=True)
class SessionSummary:
    session_id: str
    total_laps: int
    fastest_lap: LapSummary
    laps: list[LapSummary]


class TelemetryParseError(ValueError):
    """Raised when a telemetry file cannot be parsed."""


def load_telemetry_csv(file_path: Path) -> list[TelemetrySample]:
    with file_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        validate_headers(reader.fieldnames)
        return [parse_sample(row, row_number) for row_number, row in enumerate(reader, start=2)]


def validate_headers(fieldnames: Iterable[str] | None) -> None:
    if not fieldnames:
        raise TelemetryParseError("Telemetry file is empty or missing a header row.")

    missing_fields = REQUIRED_FIELDS.difference(fieldnames)
    if missing_fields:
        formatted = ", ".join(sorted(missing_fields))
        raise TelemetryParseError(f"Telemetry file is missing required fields: {formatted}")


def parse_sample(row: dict[str, str], row_number: int) -> TelemetrySample:
    try:
        return TelemetrySample(
            session_id=row["session_id"],
            lap_number=int(row["lap_number"]),
            timestamp_ms=int(row["timestamp_ms"]),
            distance_m=float(row["distance_m"]),
            speed_kmh=float(row["speed_kmh"]),
            throttle_pct=float(row["throttle_pct"]),
            brake_pct=float(row["brake_pct"]),
            steering_deg=float(row["steering_deg"]),
            gear=int(row["gear"]),
            rpm=int(row["rpm"]),
            fuel_liters=float(row["fuel_liters"]),
            latitude=parse_optional_float(row.get("latitude")),
            longitude=parse_optional_float(row.get("longitude")),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise TelemetryParseError(f"Invalid telemetry value on row {row_number}.") from exc


def parse_optional_float(value: str | None) -> float | None:
    if value is None or value == "":
        return None
    return float(value)


def summarize_session(samples: list[TelemetrySample]) -> SessionSummary:
    if not samples:
        raise TelemetryParseError("Telemetry file does not contain any samples.")

    session_ids = {sample.session_id for sample in samples}
    if len(session_ids) != 1:
        raise TelemetryParseError("Telemetry file must contain exactly one session_id.")

    laps = [
        summarize_lap(lap_samples)
        for _, lap_samples in sorted(group_samples_by_lap(samples).items())
    ]
    fastest_lap = min(laps, key=lambda lap: lap.duration_seconds)

    return SessionSummary(
        session_id=samples[0].session_id,
        total_laps=len(laps),
        fastest_lap=fastest_lap,
        laps=laps,
    )


def group_samples_by_lap(samples: list[TelemetrySample]) -> dict[int, list[TelemetrySample]]:
    grouped: dict[int, list[TelemetrySample]] = {}
    for sample in samples:
        grouped.setdefault(sample.lap_number, []).append(sample)

    return {
        lap_number: sorted(lap_samples, key=lambda sample: sample.timestamp_ms)
        for lap_number, lap_samples in grouped.items()
    }


def summarize_lap(samples: list[TelemetrySample]) -> LapSummary:
    if len(samples) < 2:
        raise TelemetryParseError("Each lap must contain at least two telemetry samples.")

    first_sample = samples[0]
    last_sample = samples[-1]
    speeds = [sample.speed_kmh for sample in samples]

    fuel_used = max(0.0, first_sample.fuel_liters - last_sample.fuel_liters)

    return LapSummary(
        lap_number=first_sample.lap_number,
        start_timestamp_ms=first_sample.timestamp_ms,
        end_timestamp_ms=last_sample.timestamp_ms,
        duration_seconds=(last_sample.timestamp_ms - first_sample.timestamp_ms) / 1000,
        average_speed_kmh=sum(speeds) / len(speeds),
        min_speed_kmh=min(speeds),
        max_speed_kmh=max(speeds),
        fuel_start_liters=first_sample.fuel_liters,
        fuel_end_liters=last_sample.fuel_liters,
        fuel_used_liters=fuel_used,
        sample_count=len(samples),
    )


def format_session_summary(summary: SessionSummary) -> str:
    lines = [
        f"Session: {summary.session_id}",
        f"Total laps: {summary.total_laps}",
        (
            "Fastest lap: "
            f"Lap {summary.fastest_lap.lap_number} - "
            f"{summary.fastest_lap.duration_seconds:.2f}s"
        ),
        "",
    ]

    for lap in summary.laps:
        lines.extend(
            [
                f"Lap {lap.lap_number}",
                f"  Duration: {lap.duration_seconds:.2f}s",
                f"  Avg speed: {lap.average_speed_kmh:.2f} km/h",
                f"  Min speed: {lap.min_speed_kmh:.2f} km/h",
                f"  Max speed: {lap.max_speed_kmh:.2f} km/h",
                f"  Fuel used: {lap.fuel_used_liters:.2f}L",
                f"  Samples: {lap.sample_count}",
                "",
            ]
        )

    return "\n".join(lines).rstrip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze an AIApexIQ telemetry CSV file.")
    parser.add_argument(
        "file_path",
        nargs="?",
        default=Path("sample_data/sample_telemetry.csv"),
        type=Path,
        help="Path to a telemetry CSV file.",
    )
    parser.add_argument(
        "--target-race-laps",
        type=int,
        default=20,
        help="Target race distance used for fuel strategy.",
    )
    parser.add_argument(
        "--safety-margin-liters",
        type=float,
        default=1.5,
        help="Fuel safety margin used for fuel strategy.",
    )
    return parser.parse_args()


def main() -> None:
    from backend.fuel_strategy import calculate_fuel_strategy, format_fuel_strategy
    from backend.insight_engine import format_driving_insights, generate_driving_insights

    args = parse_args()
    samples = load_telemetry_csv(args.file_path)
    summary = summarize_session(samples)
    print(format_session_summary(summary))
    print()
    print(format_driving_insights(generate_driving_insights(samples)))
    print()
    strategy = calculate_fuel_strategy(
        summary,
        target_race_laps=args.target_race_laps,
        safety_margin_liters=args.safety_margin_liters,
    )
    print(format_fuel_strategy(strategy))


if __name__ == "__main__":
    main()
