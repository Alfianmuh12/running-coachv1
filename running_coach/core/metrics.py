from running_coach.schemas.analytics import Activity, BasicMetrics


def estimate_calories(distance_km: float, weight_kg: float | None, elevation_gain_m: float) -> int:
    """Estimasi kalori: ~1.036 kcal/kg/km (running energy cost) + koreksi elevasi."""
    weight = weight_kg or 70.0
    base = distance_km * weight * 1.036
    climb_bonus = (elevation_gain_m or 0) * weight * 0.001  # biaya energi tambahan per meter naik
    return round(base + climb_bonus)


def compute_basic_metrics(activity: Activity) -> BasicMetrics:
    distance = activity.distance_km
    duration = activity.duration_min
    pace_sec_per_km = round((duration * 60) / distance) if distance > 0 else 0
    speed_kmh = round(distance / (duration / 60), 2) if duration > 0 else 0.0
    elevation = activity.elevation_gain_m or 0.0
    calories = estimate_calories(distance, activity.weight_kg, elevation)

    return BasicMetrics(
        distance_km=round(distance, 2),
        duration_min=round(duration, 1),
        avg_pace_sec_per_km=pace_sec_per_km,
        avg_speed_kmh=speed_kmh,
        elevation_gain_m=elevation,
        est_calories=calories,
    )
