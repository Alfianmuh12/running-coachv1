def adapt_next_workout(planned: dict, completed: dict, readiness: dict | None = None) -> dict:
    """Simple rule-based adaptive coach.

    planned: {type, target_distance_km, target_hr, target_pace}
    completed: {distance_km, avg_hr, rpe, pace_sec_per_km, completed: bool}
    readiness: {hrv_status, rhr_delta, sleep_hours, fatigue}
    """
    readiness = readiness or {}
    action = "keep"
    reason = []
    volume_multiplier = 1.0
    intensity = "same"

    if not completed.get("completed", True):
        action = "reduce"
        volume_multiplier = 0.85
        reason.append("Workout tidak selesai, turunkan volume sementara.")

    if completed.get("rpe", 0) >= 9:
        action = "reduce"
        intensity = "easier"
        volume_multiplier = min(volume_multiplier, 0.85)
        reason.append("RPE sangat tinggi, indikasi sesi terlalu berat.")

    if readiness.get("hrv_status") == "low" or readiness.get("rhr_delta", 0) >= 7:
        action = "replace_with_easy"
        intensity = "easy"
        volume_multiplier = min(volume_multiplier, 0.75)
        reason.append("Readiness buruk: HRV rendah atau RHR naik.")

    if readiness.get("sleep_hours", 8) < 5.5:
        action = "replace_with_easy"
        intensity = "easy"
        reason.append("Tidur kurang, risiko fatigue meningkat.")

    return {
        "action": action,
        "volume_multiplier": volume_multiplier,
        "intensity": intensity,
        "reason": reason or ["Data aman, lanjutkan plan."],
    }
