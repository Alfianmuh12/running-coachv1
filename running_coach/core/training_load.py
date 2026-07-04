"""Training Load Engine.

Referensi:
- Banister TRIMP (1975/1991)
- Foster Session-RPE Load (2001)
- Coggan/TrainingPeaks ATL/CTL/ACWR (rolling EWMA)
- Foster Monotony & Strain
"""
from __future__ import annotations
from datetime import date, timedelta
from statistics import pstdev, mean
from typing import List, Optional

from running_coach.schemas.analytics import Activity, AthleteContext, TrainingLoadPoint, TrainingLoadSummary


def banister_trimp(duration_min: float, avg_hr: int, hr_rest: int, hr_max: int, sex: str = "male") -> float:
    if hr_max <= hr_rest or duration_min <= 0:
        return 0.0
    hr_ratio = max(0.0, min(1.0, (avg_hr - hr_rest) / (hr_max - hr_rest)))
    if sex == "female":
        y = 0.86 * (2.718281828 ** (1.67 * hr_ratio))
    else:
        y = 0.64 * (2.718281828 ** (1.92 * hr_ratio))
    return round(duration_min * hr_ratio * y, 1)


def session_rpe_load(duration_min: float, rpe: float) -> float:
    return round(duration_min * rpe, 1)


def estimate_daily_load(activity: Activity, athlete: Optional[AthleteContext]) -> float:
    """Pilih metode terbaik yang datanya tersedia: TRIMP > sRPE > estimasi default (RPE 5)."""
    if activity.avg_hr and athlete and athlete.hr_max and athlete.hr_rest:
        return banister_trimp(
            activity.duration_min, activity.avg_hr, athlete.hr_rest, athlete.hr_max, athlete.sex.value
        )
    if activity.rpe:
        return session_rpe_load(activity.duration_min, activity.rpe)
    return session_rpe_load(activity.duration_min, 5.0)  # default moderate RPE


def _acwr_status(acwr: float) -> str:
    if acwr < 0.8:
        return "undertraining"
    if acwr <= 1.3:
        return "optimal"
    if acwr <= 1.5:
        return "caution"
    return "high_risk"


def compute_training_load(
    activities: List[Activity],
    athlete: Optional[AthleteContext] = None,
) -> TrainingLoadSummary:
    if not activities:
        return TrainingLoadSummary(points=[], monotony=0, strain=0, acwr_status="no_data", weekly_load=0)

    daily_map: dict[date, float] = {}
    for act in sorted(activities, key=lambda a: a.date):
        load = estimate_daily_load(act, athlete)
        daily_map[act.date] = daily_map.get(act.date, 0.0) + load

    start = min(daily_map.keys())
    end = max(daily_map.keys())
    all_days = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    daily_series = [daily_map.get(d, 0.0) for d in all_days]

    atl_lambda = 2 / (7 + 1)
    ctl_lambda = 2 / (42 + 1)
    atl, ctl = daily_series[0], daily_series[0]
    points: List[TrainingLoadPoint] = []
    for d, load in zip(all_days, daily_series):
        atl = atl + (load - atl) * atl_lambda
        ctl = ctl + (load - ctl) * ctl_lambda
        acwr = round(atl / ctl, 2) if ctl > 0 else 0.0
        points.append(TrainingLoadPoint(date=d, daily_load=round(load, 1), atl=round(atl, 1), ctl=round(ctl, 1), acwr=acwr))

    last7 = daily_series[-7:] if len(daily_series) >= 7 else daily_series
    weekly_load = round(sum(last7), 1)
    avg7 = mean(last7) if last7 else 0
    sd7 = pstdev(last7) if len(last7) > 1 else 0
    monotony = round(avg7 / sd7, 2) if sd7 > 0 else round(avg7, 2)
    strain = round(weekly_load * monotony, 1)

    last_acwr = points[-1].acwr if points else 0.0

    return TrainingLoadSummary(
        points=points,
        monotony=monotony,
        strain=strain,
        acwr_status=_acwr_status(last_acwr),
        weekly_load=weekly_load,
    )
