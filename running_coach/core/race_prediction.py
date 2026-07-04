"""Race Prediction Engine: Riegel formula dikalibrasi dari VDOT anchor performance."""
from __future__ import annotations
from running_coach.core.physiology import vdot_from_performance
from running_coach.schemas.analytics import RaceResult, RacePredictionResult, RacePredictionItem

STANDARD_DISTANCES = [
    ("5K", 5.0),
    ("10K", 10.0),
    ("Half Marathon", 21.0975),
    ("Marathon", 42.195),
]

RIEGEL_EXPONENT = 1.06  # fatigue factor standar Riegel untuk pelari terlatih


def predict_races(anchor: RaceResult) -> RacePredictionResult:
    vdot = vdot_from_performance(anchor.distance_km, anchor.time_minutes)
    predictions = []
    for label, dist in STANDARD_DISTANCES:
        predicted_time = anchor.time_minutes * (dist / anchor.distance_km) ** RIEGEL_EXPONENT
        pace_sec = round((predicted_time * 60) / dist)
        predictions.append(
            RacePredictionItem(
                distance_label=label,
                distance_km=dist,
                predicted_time_minutes=round(predicted_time, 1),
                predicted_pace_sec_per_km=pace_sec,
            )
        )
    return RacePredictionResult(vdot=vdot, predictions=predictions)
