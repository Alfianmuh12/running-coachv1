from __future__ import annotations
from datetime import date
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class RaceType(str, Enum):
    five_k = "5k"
    ten_k = "10k"
    half_marathon = "half_marathon"
    marathon = "marathon"


class InjuryRisk(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class RunnerProfile(BaseModel):
    runner_id: str
    age: int = Field(ge=10, le=90)
    current_weekly_km: float = Field(ge=0)
    peak_weekly_km: float = Field(ge=0)
    training_days_per_week: int = Field(ge=2, le=7)
    race_type: RaceType
    target_time_minutes: Optional[float] = None
    target_pace_sec_per_km: Optional[int] = None
    race_date: Optional[date] = None
    preparation_weeks: Optional[int] = Field(default=None, ge=2, le=52)
    current_5k_minutes: Optional[float] = None
    current_10k_minutes: Optional[float] = None
    current_hm_minutes: Optional[float] = None
    hr_max: Optional[int] = None
    hr_rest: Optional[int] = None
    lthr: Optional[int] = None
    injury_risk: InjuryRisk = InjuryRisk.medium
    preferred_long_run_day: str = "sunday"


class Workout(BaseModel):
    week: int
    day: str
    type: str
    title: str
    description: str
    target_distance_km: Optional[float] = None
    target_duration_min: Optional[int] = None
    target_pace: Optional[str] = None
    target_hr: Optional[str] = None
    priority: str = "normal"


class WeekPlan(BaseModel):
    week: int
    focus: str
    target_weekly_km: float
    workouts: List[Workout]


class TrainingPlan(BaseModel):
    runner_id: str
    method: str
    race_type: RaceType
    preparation_weeks: int
    feasibility_score: int
    warnings: List[str]
    explanation: str
    weeks: List[WeekPlan]
