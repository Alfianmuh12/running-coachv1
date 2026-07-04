from running_coach.schemas.plans import RunnerProfile, TrainingPlan, WeekPlan
from running_coach.core.feasibility import preparation_weeks, feasibility_score, target_pace_sec
from running_coach.core.progression import weekly_mileage_progression
from running_coach.core.selector import select_method
from running_coach.core.zones import pace_range_from_target, hrr_zones, lthr_zones
from running_coach.methods.base_building import BaseBuilding
from running_coach.methods.eighty_twenty import EightyTwenty
from running_coach.methods.norwegian import NorwegianSingleThreshold
from running_coach.methods.jack_daniels import JackDanielsInspired
from running_coach.methods.hansons import HansonsLite
from running_coach.methods.pfitzinger import PfitzingerLite

METHODS = {
    "base_building": BaseBuilding,
    "80_20": EightyTwenty,
    "norwegian_single_threshold": NorwegianSingleThreshold,
    "jack_daniels_inspired": JackDanielsInspired,
    "hansons_lite": HansonsLite,
    "pfitzinger_lite": PfitzingerLite,
}


def generate_training_plan(profile: RunnerProfile) -> TrainingPlan:
    weeks = preparation_weeks(profile)
    score, warnings = feasibility_score(profile, weeks)
    method_key = select_method(profile, weeks, score)

    pace_zones = pace_range_from_target(target_pace_sec(profile))
    hr_zones = lthr_zones(profile.lthr) or hrr_zones(profile.hr_max, profile.hr_rest)

    method = METHODS[method_key](profile, pace_zones, hr_zones)
    weekly_km = weekly_mileage_progression(
        profile.current_weekly_km,
        profile.peak_weekly_km,
        weeks,
        profile.injury_risk.value,
    )

    week_plans = []
    for i, km in enumerate(weekly_km, start=1):
        focus, workouts = method.build_week(i, km, weeks)
        week_plans.append(WeekPlan(week=i, focus=focus, target_weekly_km=km, workouts=workouts))

    explanation = (
        f"Metode dipilih: {method.name}. Dipilih berdasarkan mileage {profile.current_weekly_km} km/minggu, "
        f"{profile.training_days_per_week} hari latihan, race {profile.race_type.value}, "
        f"risiko cedera {profile.injury_risk.value}, dan durasi persiapan {weeks} minggu."
    )

    return TrainingPlan(
        runner_id=profile.runner_id,
        method=method.name,
        race_type=profile.race_type,
        preparation_weeks=weeks,
        feasibility_score=score,
        warnings=warnings,
        explanation=explanation,
        weeks=week_plans,
    )
