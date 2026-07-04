from typing import List, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from running_coach.schemas.plans import RunnerProfile, TrainingPlan
from running_coach.core.planner import generate_training_plan

from running_coach.schemas.analytics import (
    Activity, AthleteContext, DailyReadiness, RaceResult,
    BasicMetrics, PhysiologyMetrics, TrainingLoadSummary, RecoveryResult,
    RacePredictionResult, CoachInsight,
)
from running_coach.core.metrics import compute_basic_metrics
from running_coach.core.physiology import compute_physiology
from running_coach.core.training_load import compute_training_load
from running_coach.core.recovery import compute_recovery
from running_coach.core.race_prediction import predict_races
from running_coach.core.ai_coach import generate_activity_insight, generate_race_readiness_insight

app = FastAPI(title="Running Coach Engine API")

# Izinkan dashboard statis (di-hosting terpisah, mis. Netlify/Vercel) memanggil API ini.
# Untuk production, ganti allow_origins=["*"] dengan domain frontend yang spesifik.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/plans/generate", response_model=TrainingPlan)
def generate_plan(profile: RunnerProfile):
    return generate_training_plan(profile)


# ---------------- Analytics Engine ----------------

class ActivityAnalyzeRequest(BaseModel):
    activity: Activity
    athlete: Optional[AthleteContext] = None
    recent_races: Optional[List[RaceResult]] = None
    history: Optional[List[Activity]] = None  # untuk training load
    readiness: Optional[List[DailyReadiness]] = None


class ActivityAnalyzeResponse(BaseModel):
    basic: BasicMetrics
    physiology: PhysiologyMetrics
    training_load: Optional[TrainingLoadSummary] = None
    recovery: Optional[RecoveryResult] = None
    coach_insight: CoachInsight


@app.post("/activities/analyze", response_model=ActivityAnalyzeResponse)
def analyze_activity(req: ActivityAnalyzeRequest):
    basic = compute_basic_metrics(req.activity)
    physiology = compute_physiology(req.activity, req.recent_races)

    training_load = None
    if req.history:
        all_acts = req.history if req.activity.activity_id in {a.activity_id for a in req.history} else req.history + [req.activity]
        training_load = compute_training_load(all_acts, req.athlete)

    recovery = compute_recovery(req.readiness) if req.readiness else None

    insight = generate_activity_insight(basic, physiology, training_load, recovery)

    return ActivityAnalyzeResponse(
        basic=basic, physiology=physiology, training_load=training_load,
        recovery=recovery, coach_insight=insight,
    )


class TrainingLoadRequest(BaseModel):
    activities: List[Activity]
    athlete: Optional[AthleteContext] = None


@app.post("/analytics/training-load", response_model=TrainingLoadSummary)
def analytics_training_load(req: TrainingLoadRequest):
    return compute_training_load(req.activities, req.athlete)


class RecoveryRequest(BaseModel):
    readiness: List[DailyReadiness]


@app.post("/analytics/recovery", response_model=RecoveryResult)
def analytics_recovery(req: RecoveryRequest):
    return compute_recovery(req.readiness)


class RacePredictionRequest(BaseModel):
    anchor: RaceResult
    recovery: Optional[RecoveryResult] = None


class RacePredictionResponse(BaseModel):
    prediction: RacePredictionResult
    coach_insight: CoachInsight


@app.post("/analytics/race-prediction", response_model=RacePredictionResponse)
def analytics_race_prediction(req: RacePredictionRequest):
    prediction = predict_races(req.anchor)
    insight = generate_race_readiness_insight(prediction, req.recovery)
    return RacePredictionResponse(prediction=prediction, coach_insight=insight)


class CoachInsightRequest(BaseModel):
    activity: Activity
    athlete: Optional[AthleteContext] = None
    recent_races: Optional[List[RaceResult]] = None
    history: Optional[List[Activity]] = None
    readiness: Optional[List[DailyReadiness]] = None


@app.post("/coach/insight", response_model=CoachInsight)
def coach_insight(req: CoachInsightRequest):
    basic = compute_basic_metrics(req.activity)
    physiology = compute_physiology(req.activity, req.recent_races)
    training_load = compute_training_load(req.history, req.athlete) if req.history else None
    recovery = compute_recovery(req.readiness) if req.readiness else None
    return generate_activity_insight(basic, physiology, training_load, recovery)
