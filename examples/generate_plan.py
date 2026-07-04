import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from running_coach.schemas.plans import RunnerProfile
from running_coach.core.planner import generate_training_plan

profile = RunnerProfile(
    runner_id="alfian",
    age=24,
    current_weekly_km=35,
    peak_weekly_km=50,
    training_days_per_week=5,
    race_type="half_marathon",
    target_time_minutes=110,
    preparation_weeks=12,
    current_5k_minutes=25.5,
    hr_max=206,
    hr_rest=49,
    lthr=187,
    injury_risk="medium",
    preferred_long_run_day="sunday",
)

plan = generate_training_plan(profile)
print(plan.model_dump_json(indent=2))
