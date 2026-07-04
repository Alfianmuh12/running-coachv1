"""Recovery Engine: HRV trend, resting HR trend, sleep score, composite recovery score."""
from __future__ import annotations
from statistics import mean, pstdev
from typing import List

from running_coach.schemas.analytics import DailyReadiness, RecoveryResult


def _trend_label(recent_avg: float, baseline_avg: float, baseline_sd: float, higher_is_better: bool) -> str:
    if baseline_sd == 0:
        return "stabil"
    z = (recent_avg - baseline_avg) / baseline_sd
    if not higher_is_better:
        z = -z
    if z >= 0.5:
        return "membaik"
    if z <= -0.5:
        return "menurun"
    return "stabil"


def _sleep_score(readiness: List[DailyReadiness]) -> int:
    hours = [r.sleep_hours for r in readiness if r.sleep_hours is not None]
    quality = [r.sleep_quality for r in readiness if r.sleep_quality is not None]
    if not hours and not quality:
        return 70  # default netral
    hour_score = min(100, (mean(hours) / 8.0) * 100) if hours else 70
    quality_score = mean(quality) if quality else hour_score
    return round((hour_score * 0.5) + (quality_score * 0.5))


def compute_recovery(readiness_history: List[DailyReadiness]) -> RecoveryResult:
    if not readiness_history:
        return RecoveryResult(
            recovery_score=70, hrv_trend="stabil", rhr_trend="stabil", sleep_score=70,
            status="unknown", notes=["Data readiness belum cukup untuk analisis."],
        )

    ordered = sorted(readiness_history, key=lambda r: r.date)
    recent = ordered[-7:] if len(ordered) >= 7 else ordered
    baseline = ordered[:-7] if len(ordered) > 7 else ordered

    hrv_recent = [r.hrv_ms for r in recent if r.hrv_ms is not None]
    hrv_base = [r.hrv_ms for r in baseline if r.hrv_ms is not None] or hrv_recent
    rhr_recent = [r.resting_hr for r in recent if r.resting_hr is not None]
    rhr_base = [r.resting_hr for r in baseline if r.resting_hr is not None] or rhr_recent

    notes = []
    hrv_trend, rhr_trend = "stabil", "stabil"
    hrv_z = 0.0
    rhr_z = 0.0

    if hrv_recent and hrv_base:
        base_avg, base_sd = mean(hrv_base), (pstdev(hrv_base) or 1)
        recent_avg = mean(hrv_recent)
        hrv_z = (recent_avg - base_avg) / base_sd
        hrv_trend = _trend_label(recent_avg, base_avg, base_sd, higher_is_better=True)
        if hrv_trend == "menurun":
            notes.append("HRV menurun dibanding baseline — indikasi akumulasi fatigue/stress.")

    if rhr_recent and rhr_base:
        base_avg, base_sd = mean(rhr_base), (pstdev(rhr_base) or 1)
        recent_avg = mean(rhr_recent)
        rhr_z = (recent_avg - base_avg) / base_sd
        rhr_trend = _trend_label(recent_avg, base_avg, base_sd, higher_is_better=False)
        if rhr_trend == "menurun":  # rhr naik -> label 'menurun' pada scoring (karena inverse)
            notes.append("Resting HR naik dibanding baseline — tanda kurang recovery.")

    sleep_score = _sleep_score(recent)

    hrv_component = max(0, min(100, 50 + hrv_z * 20))
    rhr_component = max(0, min(100, 50 - rhr_z * 20))
    recovery_score = round(hrv_component * 0.4 + rhr_component * 0.3 + sleep_score * 0.3)
    recovery_score = max(0, min(100, recovery_score))

    if recovery_score >= 75:
        status = "siap"
    elif recovery_score >= 55:
        status = "cukup"
    elif recovery_score >= 35:
        status = "waspada"
    else:
        status = "buruk"

    if sleep_score < 60:
        notes.append("Durasi/kualitas tidur di bawah optimal, perhatikan sleep hygiene.")
    if not notes:
        notes.append("Indikator recovery dalam kondisi baik.")

    return RecoveryResult(
        recovery_score=recovery_score,
        hrv_trend=hrv_trend,
        rhr_trend=rhr_trend,
        sleep_score=sleep_score,
        status=status,
        notes=notes,
    )
