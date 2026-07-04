from datetime import date
from dateutil.relativedelta import relativedelta
from running_coach.schemas.plans import RunnerProfile

RACE_KM = {"5k": 5, "10k": 10, "half_marathon": 21.0975, "marathon": 42.195}


def preparation_weeks(profile: RunnerProfile, today: date | None = None) -> int:
    if profile.preparation_weeks:
        return profile.preparation_weeks
    if profile.race_date:
        today = today or date.today()
        return max(2, (profile.race_date - today).days // 7)
    return 12


def target_pace_sec(profile: RunnerProfile) -> int | None:
    if profile.target_pace_sec_per_km:
        return profile.target_pace_sec_per_km
    if profile.target_time_minutes:
        km = RACE_KM[profile.race_type.value]
        return int(profile.target_time_minutes * 60 / km)
    return None


def riegel_predict(base_distance_km: float, base_time_min: float, target_distance_km: float) -> float:
    return base_time_min * (target_distance_km / base_distance_km) ** 1.06


def estimate_current_race_minutes(profile: RunnerProfile) -> float | None:
    race_km = RACE_KM[profile.race_type.value]
    if profile.race_type.value == "5k" and profile.current_5k_minutes:
        return profile.current_5k_minutes
    if profile.race_type.value == "10k" and profile.current_10k_minutes:
        return profile.current_10k_minutes
    if profile.race_type.value == "half_marathon" and profile.current_hm_minutes:
        return profile.current_hm_minutes
    if profile.current_5k_minutes:
        return riegel_predict(5, profile.current_5k_minutes, race_km)
    if profile.current_10k_minutes:
        return riegel_predict(10, profile.current_10k_minutes, race_km)
    if profile.current_hm_minutes:
        return riegel_predict(21.0975, profile.current_hm_minutes, race_km)
    return None


def feasibility_score(profile: RunnerProfile, weeks: int) -> tuple[int, list[str]]:
    warnings: list[str] = []
    score = 70

    race_km = RACE_KM[profile.race_type.value]
    target_min = profile.target_time_minutes
    current_pred = estimate_current_race_minutes(profile)

    min_mileage = {
        "5k": 15,
        "10k": 25,
        "half_marathon": 35,
        "marathon": 55,
    }[profile.race_type.value]

    if profile.current_weekly_km < min_mileage:
        diff = min_mileage - profile.current_weekly_km
        score -= int(diff * 1.3)
        warnings.append(f"Mileage sekarang masih rendah untuk {profile.race_type.value}. Minimal aman sekitar {min_mileage} km/minggu.")

    if weeks < 8:
        score -= 15
        warnings.append("Preparation kurang dari 8 minggu, jadi progres harus konservatif.")
    elif weeks >= 12:
        score += 8

    if current_pred and target_min:
        improvement = (current_pred - target_min) / current_pred
        if improvement > 0.12:
            score -= 25
            warnings.append("Target membutuhkan peningkatan >12%, kemungkinan cukup agresif.")
        elif improvement > 0.07:
            score -= 12
            warnings.append("Target cukup menantang, perlu konsistensi tinggi.")
        elif improvement < 0.03:
            score += 8

    if profile.injury_risk.value == "high":
        score -= 18
        warnings.append("Risiko cedera tinggi: intensitas dan kenaikan volume harus dibatasi.")
    elif profile.injury_risk.value == "low":
        score += 5

    if profile.training_days_per_week < 4 and profile.race_type.value in ["half_marathon", "marathon"]:
        score -= 10
        warnings.append("Jumlah hari latihan rendah untuk target jarak jauh.")

    return max(5, min(98, score)), warnings
