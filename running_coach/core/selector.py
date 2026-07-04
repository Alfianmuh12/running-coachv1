from running_coach.schemas.plans import RunnerProfile


def select_method(profile: RunnerProfile, weeks: int, feasibility: int) -> str:
    km = profile.current_weekly_km
    days = profile.training_days_per_week
    race = profile.race_type.value
    injury = profile.injury_risk.value

    if injury == "high" or km < 20:
        return "base_building"
    if days <= 3:
        return "80_20"
    if race == "marathon" and km >= 55 and weeks >= 12:
        return "pfitzinger_lite"
    if race in ["half_marathon", "marathon"] and km >= 45 and days >= 5:
        return "hansons_lite"
    if km >= 30 and days >= 4 and profile.lthr:
        return "norwegian_single_threshold"
    if km >= 25 and days >= 4:
        return "jack_daniels_inspired"
    return "80_20"
