from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from backend.fuel_strategy import calculate_fuel_strategy
from backend.insight_engine import generate_driving_insights
from backend.telemetry_parser import load_telemetry_csv, summarize_session


def analyze_telemetry_file(
    file_path: Path,
    target_race_laps: int = 20,
    safety_margin_liters: float = 1.5,
) -> dict[str, Any]:
    samples = load_telemetry_csv(file_path)
    session_summary = summarize_session(samples)
    driving_insights = generate_driving_insights(samples)
    fuel_strategy = calculate_fuel_strategy(
        session_summary,
        target_race_laps=target_race_laps,
        safety_margin_liters=safety_margin_liters,
    )

    return {
        "session": {
            "session_id": session_summary.session_id,
            "total_laps": session_summary.total_laps,
            "fastest_lap_number": session_summary.fastest_lap.lap_number,
            "fastest_lap_seconds": session_summary.fastest_lap.duration_seconds,
            "laps": [asdict(lap) for lap in session_summary.laps],
        },
        "driving_insights": [asdict(insight) for insight in driving_insights],
        "fuel_strategy": asdict(fuel_strategy),
    }
