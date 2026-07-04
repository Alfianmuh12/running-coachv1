"""Physiology Engine.

Implementasi berbasis:
- Daniels & Gilbert VDOT formula (VO2/VDOT estimation)
- Aerobic decoupling (Pace:HR drift, ala TrainingPeaks/Joe Friel)
- Efficiency Factor (EF)
- Critical Speed two-point model (Monod & Scherrer / Moritani)
"""
from __future__ import annotations
import math
from typing import List, Optional, Tuple

from running_coach.schemas.analytics import Activity, RaceResult, PhysiologyMetrics


def vo2_from_velocity(v_m_per_min: float) -> float:
    """VO2 (ml/kg/min) dari kecepatan, formula Daniels & Gilbert."""
    return -4.60 + 0.182258 * v_m_per_min + 0.000104 * v_m_per_min ** 2


def percent_vo2max_from_time(t_min: float) -> float:
    """Fraksi VO2max yang bisa dipertahankan selama t menit (Daniels & Gilbert)."""
    return (
        0.2989558 * math.exp(-0.1932605 * t_min)
        + 0.1894393 * math.exp(-0.012778 * t_min)
        + 0.8
    )


def vdot_from_performance(distance_km: float, time_minutes: float) -> float:
    """Estimasi VDOT dari satu hasil race/time-trial."""
    if distance_km <= 0 or time_minutes <= 0:
        return 0.0
    v = (distance_km * 1000) / time_minutes  # m/min
    vo2 = vo2_from_velocity(v)
    pct = percent_vo2max_from_time(time_minutes)
    return round(vo2 / pct, 2)


def velocity_at_fraction(vdot: float, fraction: float) -> float:
    """Solve kecepatan (m/min) di mana VO2 = vdot * fraction (invers formula Daniels)."""
    target_vo2 = vdot * fraction
    a, b, c = 0.000104, 0.182258, -(4.60 + target_vo2)
    disc = b ** 2 - 4 * a * c
    if disc < 0:
        return 0.0
    v = (-b + math.sqrt(disc)) / (2 * a)
    return max(v, 0.0)


def pace_sec_per_km_from_velocity(v_m_per_min: float) -> int:
    if v_m_per_min <= 0:
        return 0
    return round(60000 / v_m_per_min)


def estimate_threshold_pace(vdot: float) -> int:
    """Threshold/tempo pace ~ upaya yang tertahan ~60 menit (~86-88% VO2max praktis)."""
    v = velocity_at_fraction(vdot, 0.88)
    return pace_sec_per_km_from_velocity(v)


def estimate_vo2max_zone_paces(vdot: float) -> dict:
    zones = {"easy": 0.70, "marathon": 0.82, "threshold": 0.88, "interval": 0.98, "repetition": 1.05}
    return {
        name: pace_sec_per_km_from_velocity(velocity_at_fraction(vdot, frac))
        for name, frac in zones.items()
    }


def hr_drift_pct(samples: List) -> Optional[float]:
    """Aerobic decoupling: bandingkan rasio pace:HR paruh pertama vs kedua.

    samples: list of ActivitySample (t_sec, distance_m, hr)
    Return: persen kenaikan decoupling (positif = drift, tanda fatigue/panas/kurang aerobic base)
    """
    valid = [s for s in samples if s.hr and s.hr > 0]
    if len(valid) < 10:
        return None
    mid_idx = len(valid) // 2
    first, second = valid[:mid_idx], valid[mid_idx:]

    def speed_hr_ratio(chunk):
        if len(chunk) < 2:
            return None
        dt = chunk[-1].t_sec - chunk[0].t_sec
        dd = chunk[-1].distance_m - chunk[0].distance_m
        if dt <= 0 or dd <= 0:
            return None
        speed_m_s = dd / dt
        avg_hr = sum(c.hr for c in chunk) / len(chunk)
        if avg_hr <= 0:
            return None
        return speed_m_s / avg_hr

    r1, r2 = speed_hr_ratio(first), speed_hr_ratio(second)
    if not r1 or not r2:
        return None
    drift = ((r1 - r2) / r1) * 100
    return round(drift, 1)


def efficiency_factor(avg_speed_kmh: float, avg_hr: Optional[int]) -> Optional[float]:
    """EF = kecepatan (m/menit) / HR rata-rata. Naik dari waktu ke waktu = fitness aerobik membaik."""
    if not avg_hr or avg_hr <= 0:
        return None
    speed_m_min = avg_speed_kmh * 1000 / 60
    return round(speed_m_min / avg_hr, 3)


def critical_speed(race_results: List[RaceResult]) -> Optional[Tuple[float, float]]:
    """Two/multi-point Critical Speed model: distance = CS*time + D'.

    Regresi linear distance(m) vs time(s) antar beberapa hasil race/time-trial.
    Return (critical_speed_kmh, d_prime_meters).
    """
    pts = [(r.time_minutes * 60, r.distance_km * 1000) for r in race_results if r.time_minutes > 0]
    if len(pts) < 2:
        return None
    n = len(pts)
    sum_t = sum(p[0] for p in pts)
    sum_d = sum(p[1] for p in pts)
    sum_tt = sum(p[0] ** 2 for p in pts)
    sum_td = sum(p[0] * p[1] for p in pts)
    denom = n * sum_tt - sum_t ** 2
    if denom == 0:
        return None
    cs_m_per_s = (n * sum_td - sum_t * sum_d) / denom
    d_prime = (sum_d - cs_m_per_s * sum_t) / n
    cs_kmh = round(cs_m_per_s * 3.6, 2)
    return cs_kmh, round(d_prime, 1)


def compute_physiology(
    activity: Activity,
    recent_races: Optional[List[RaceResult]] = None,
) -> PhysiologyMetrics:
    recent_races = recent_races or []
    vdot = None
    threshold_pace = None
    if recent_races:
        best = min(recent_races, key=lambda r: vdot_from_performance(r.distance_km, r.time_minutes) * -1)
        vdot = vdot_from_performance(best.distance_km, best.time_minutes)
        threshold_pace = estimate_threshold_pace(vdot)

    drift = hr_drift_pct(activity.samples) if activity.samples else None
    ef = efficiency_factor(
        activity.distance_km / (activity.duration_min / 60) if activity.duration_min else 0,
        activity.avg_hr,
    )
    cs = critical_speed(recent_races) if len(recent_races) >= 2 else None

    economy_note = None
    if drift is not None:
        if drift > 8:
            economy_note = "Decoupling tinggi — indikasi fatigue, panas berlebih, atau aerobic base belum cukup kuat."
        elif drift > 5:
            economy_note = "Decoupling sedang, masih dalam batas wajar untuk long run/steady."
        else:
            economy_note = "Decoupling rendah — kontrol aerobik dan running economy sangat baik pada sesi ini."

    return PhysiologyMetrics(
        vdot=vdot,
        vo2max_estimate=vdot,  # VDOT ~ approx VO2max fungsional untuk keperluan pelatihan
        threshold_pace_sec_per_km=threshold_pace,
        lthr_estimate=None,
        hr_drift_pct=drift,
        efficiency_factor=ef,
        running_economy_note=economy_note,
        critical_speed_kmh=cs[0] if cs else None,
    )
