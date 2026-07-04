def weekly_mileage_progression(current_km: float, peak_km: float, weeks: int, injury_risk: str) -> list[float]:
    if weeks <= 0:
        return []
    max_growth = {"low": 1.12, "medium": 1.09, "high": 1.06}.get(injury_risk, 1.08)
    planned = []
    km = max(5.0, current_km)
    target_peak = max(current_km, min(peak_km * 1.05 if peak_km else current_km * 1.25, current_km * 1.35))
    for w in range(1, weeks + 1):
        if w > weeks - 2:
            # taper
            factor = 0.75 if w == weeks - 1 else 0.55
            planned.append(round(max(8, km * factor), 1))
            continue
        if w % 4 == 0:
            planned.append(round(km * 0.78, 1))
        else:
            km = min(target_peak, km * max_growth)
            planned.append(round(km, 1))
    return planned
