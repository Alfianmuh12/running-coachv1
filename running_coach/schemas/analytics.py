from __future__ import annotations
from datetime import date as _date
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class Sex(str, Enum):
    male = "male"
    female = "female"


class ActivitySample(BaseModel):
    """Satu titik data dalam aktivitas (per detik/beberapa detik)."""
    t_sec: int
    distance_m: float
    hr: Optional[int] = None
    elevation_m: Optional[float] = None
    cadence: Optional[int] = None


class Activity(BaseModel):
    activity_id: str
    date: _date
    sport: str = "run"
    distance_km: float
    duration_min: float
    avg_hr: Optional[int] = None
    max_hr: Optional[int] = None
    elevation_gain_m: Optional[float] = None
    rpe: Optional[float] = Field(default=None, ge=0, le=10)
    samples: Optional[List[ActivitySample]] = None
    weight_kg: Optional[float] = None


class AthleteContext(BaseModel):
    age: int
    sex: Sex = Sex.male
    weight_kg: Optional[float] = None
    hr_max: Optional[int] = None
    hr_rest: Optional[int] = None
    lthr: Optional[int] = None


class DailyReadiness(BaseModel):
    date: _date
    hrv_ms: Optional[float] = None
    resting_hr: Optional[int] = None
    sleep_hours: Optional[float] = None
    sleep_quality: Optional[float] = Field(default=None, ge=0, le=100)


class RaceResult(BaseModel):
    distance_km: float
    time_minutes: float
    date: Optional[_date] = None


# ---------- Response models ----------

class BasicMetrics(BaseModel):
    distance_km: float
    duration_min: float
    avg_pace_sec_per_km: int
    avg_speed_kmh: float
    elevation_gain_m: float
    est_calories: int


class PhysiologyMetrics(BaseModel):
    vdot: Optional[float] = None
    vo2max_estimate: Optional[float] = None
    threshold_pace_sec_per_km: Optional[int] = None
    lthr_estimate: Optional[int] = None
    hr_drift_pct: Optional[float] = None
    efficiency_factor: Optional[float] = None
    running_economy_note: Optional[str] = None
    critical_speed_kmh: Optional[float] = None


class TrainingLoadPoint(BaseModel):
    date: _date
    daily_load: float
    atl: float
    ctl: float
    acwr: float


class TrainingLoadSummary(BaseModel):
    points: List[TrainingLoadPoint]
    monotony: float
    strain: float
    acwr_status: str
    weekly_load: float


class RecoveryResult(BaseModel):
    recovery_score: int
    hrv_trend: str
    rhr_trend: str
    sleep_score: int
    status: str
    notes: List[str]


class RacePredictionItem(BaseModel):
    distance_label: str
    distance_km: float
    predicted_time_minutes: float
    predicted_pace_sec_per_km: int


class RacePredictionResult(BaseModel):
    vdot: float
    predictions: List[RacePredictionItem]


class FullAnalyticsResult(BaseModel):
    basic: BasicMetrics
    physiology: PhysiologyMetrics


class CoachInsight(BaseModel):
    headline: str
    narrative: str
    flags: List[str]
    recommendations: List[str]
