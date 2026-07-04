"""AI Coach Narrative Engine.

Expert-system berbasis sport-science: mengubah hasil kuantitatif (training load,
physiology, recovery, race prediction) menjadi insight bahasa natural yang actionable,
mengikuti gaya penjelasan pelatih manusia berpengalaman.
"""
from __future__ import annotations
from typing import Optional

from running_coach.core.zones import format_pace
from running_coach.schemas.analytics import (
    BasicMetrics, PhysiologyMetrics, TrainingLoadSummary, RecoveryResult,
    RacePredictionResult, CoachInsight,
)


def generate_activity_insight(
    basic: BasicMetrics,
    physiology: PhysiologyMetrics,
    training_load: Optional[TrainingLoadSummary] = None,
    recovery: Optional[RecoveryResult] = None,
) -> CoachInsight:
    flags: list[str] = []
    recs: list[str] = []
    parts: list[str] = []

    pace_str = format_pace(basic.avg_pace_sec_per_km)
    parts.append(
        f"Sesi ini menempuh {basic.distance_km} km dalam {basic.duration_min} menit "
        f"(pace rata-rata {pace_str}, {basic.avg_speed_kmh} km/jam)."
    )

    if physiology.hr_drift_pct is not None:
        if physiology.hr_drift_pct > 8:
            flags.append("high_decoupling")
            parts.append(
                f"Decoupling pace:HR tercatat {physiology.hr_drift_pct}% — cukup tinggi, "
                "kemungkinan besar dipengaruhi fatigue, panas, atau intensitas yang sedikit "
                "berlebih untuk sesi easy/steady."
            )
            recs.append("Turunkan intensitas easy run 5-10 detik/km pada sesi berikutnya dan cek hidrasi.")
        elif physiology.hr_drift_pct > 5:
            parts.append(
                f"Decoupling {physiology.hr_drift_pct}% masih dalam batas wajar untuk long run/steady."
            )
        else:
            parts.append(
                f"Decoupling hanya {physiology.hr_drift_pct}% — kontrol aerobik sangat baik, "
                "tanda base aerobik sedang solid."
            )

    if physiology.efficiency_factor:
        parts.append(f"Efficiency Factor sesi ini {physiology.efficiency_factor} (m/menit per bpm).")

    if physiology.threshold_pace_sec_per_km:
        parts.append(
            f"Estimasi threshold pace saat ini sekitar {format_pace(physiology.threshold_pace_sec_per_km)}."
        )

    if training_load:
        last = training_load.points[-1] if training_load.points else None
        if last:
            parts.append(
                f"ACWR saat ini {last.acwr} ({training_load.acwr_status}), "
                f"monotony {training_load.monotony}, strain {training_load.strain}."
            )
            if training_load.acwr_status == "high_risk":
                flags.append("acwr_high_risk")
                recs.append("ACWR di atas 1.5 — risiko cedera meningkat signifikan, masukkan easy/recovery day.")
            elif training_load.acwr_status == "caution":
                flags.append("acwr_caution")
                recs.append("ACWR mendekati zona waspada, hindari penambahan volume/intensitas mendadak minggu ini.")
            elif training_load.acwr_status == "undertraining":
                recs.append("ACWR rendah — masih ada ruang aman untuk menambah volume secara bertahap.")

            if training_load.monotony > 2.0:
                flags.append("high_monotony")
                recs.append("Monotony tinggi — variasikan intensitas antar hari agar tubuh tidak stagnan/overuse.")

    if recovery:
        parts.append(
            f"Recovery score {recovery.recovery_score}/100 (status: {recovery.status}), "
            f"tren HRV {recovery.hrv_trend}, sleep score {recovery.sleep_score}."
        )
        if recovery.status in ("waspada", "buruk"):
            flags.append("low_recovery")
            recs.append("Recovery rendah — prioritaskan tidur dan pertimbangkan sesi easy/off hari ini.")

    if not recs:
        recs.append("Data terlihat sehat, lanjutkan program sesuai rencana.")

    headline = _build_headline(flags)
    narrative = " ".join(parts)

    return CoachInsight(headline=headline, narrative=narrative, flags=flags, recommendations=recs)


def _build_headline(flags: list[str]) -> str:
    if "acwr_high_risk" in flags or "low_recovery" in flags:
        return "Perhatian: indikator risiko meningkat"
    if "high_decoupling" in flags or "acwr_caution" in flags or "high_monotony" in flags:
        return "Waspada: beberapa metrik perlu perhatian"
    return "Kondisi baik, lanjutkan progres"


def generate_race_readiness_insight(race_prediction: RacePredictionResult, recovery: Optional[RecoveryResult] = None) -> CoachInsight:
    parts = [f"VDOT saat ini diestimasi {race_prediction.vdot}."]
    for p in race_prediction.predictions:
        parts.append(
            f"{p.distance_label}: prediksi {round(p.predicted_time_minutes)} menit "
            f"(pace {format_pace(p.predicted_pace_sec_per_km)})."
        )
    flags, recs = [], []
    if recovery and recovery.status in ("waspada", "buruk"):
        flags.append("low_recovery")
        recs.append("Recovery sedang rendah menjelang target race — prioritaskan taper dan tidur.")
    if not recs:
        recs.append("Fitness on-track, pertahankan konsistensi training menuju race day.")
    return CoachInsight(
        headline="Proyeksi Race Performance",
        narrative=" ".join(parts),
        flags=flags,
        recommendations=recs,
    )
