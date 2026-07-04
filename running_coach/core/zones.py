def pace_range_from_target(target_sec_per_km: int | None) -> dict:
    if not target_sec_per_km:
        return {
            "easy": "conversational",
            "steady": "moderate",
            "threshold": "comfortably hard",
            "interval": "hard"
        }
    return {
        "easy": format_range(target_sec_per_km + 75, target_sec_per_km + 130),
        "steady": format_range(target_sec_per_km + 35, target_sec_per_km + 70),
        "threshold": format_range(target_sec_per_km + 5, target_sec_per_km + 25),
        "race": format_range(target_sec_per_km - 5, target_sec_per_km + 5),
        "interval": format_range(target_sec_per_km - 35, target_sec_per_km - 10),
    }


def hrr_zones(hr_max: int | None, hr_rest: int | None) -> dict:
    if not hr_max or not hr_rest:
        return {}
    reserve = hr_max - hr_rest
    def calc(lo, hi):
        return f"{round(hr_rest + reserve * lo)}-{round(hr_rest + reserve * hi)} bpm"
    return {
        "z1": calc(0.50, 0.60),
        "z2": calc(0.60, 0.70),
        "z3": calc(0.70, 0.80),
        "z4": calc(0.80, 0.90),
        "z5": calc(0.90, 1.00),
    }


def lthr_zones(lthr: int | None) -> dict:
    if not lthr:
        return {}
    return {
        "easy": f"<{round(lthr*0.85)} bpm",
        "steady": f"{round(lthr*0.85)}-{round(lthr*0.90)} bpm",
        "threshold": f"{round(lthr*0.92)}-{round(lthr*0.98)} bpm",
        "vo2": f">{round(lthr*1.00)} bpm",
    }


def format_pace(sec: int) -> str:
    m, s = divmod(max(1, int(sec)), 60)
    return f"{m}:{s:02d}/km"


def format_range(a: int, b: int) -> str:
    return f"{format_pace(a)} - {format_pace(b)}"
