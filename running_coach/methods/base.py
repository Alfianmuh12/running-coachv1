from abc import ABC, abstractmethod
from running_coach.schemas.plans import RunnerProfile, Workout

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


class TrainingMethod(ABC):
    name: str

    def __init__(self, profile: RunnerProfile, pace_zones: dict, hr_zones: dict):
        self.profile = profile
        self.pace_zones = pace_zones
        self.hr_zones = hr_zones

    @abstractmethod
    def build_week(self, week: int, target_km: float, total_weeks: int) -> tuple[str, list[Workout]]:
        raise NotImplementedError

    def easy(self, week, day, km, title="Easy Run"):
        return Workout(
            week=week, day=day, type="easy", title=title,
            description="Lari santai. Harus conversational dan tidak mengejar pace.",
            target_distance_km=round(km, 1),
            target_pace=self.pace_zones.get("easy"),
            target_hr=self.hr_zones.get("easy") or self.hr_zones.get("z2"),
        )

    def rest(self, week, day):
        return Workout(
            week=week, day=day, type="rest", title="Rest / Mobility",
            description="Istirahat, mobility ringan, atau jalan santai.",
            priority="low"
        )

    def long_run(self, week, day, km):
        return Workout(
            week=week, day=day, type="long_run", title="Long Run",
            description="Long run easy. Fokus durasi, fueling, dan stabilitas HR.",
            target_distance_km=round(km, 1),
            target_pace=self.pace_zones.get("easy"),
            target_hr=self.hr_zones.get("easy") or self.hr_zones.get("z2"),
            priority="high"
        )

    def strides(self, week, day, km):
        return Workout(
            week=week, day=day, type="easy_strides", title="Easy + Strides",
            description="Easy run lalu 6x20 detik strides, recovery jalan/jogging penuh.",
            target_distance_km=round(km, 1),
            target_pace=self.pace_zones.get("easy"),
            target_hr=self.hr_zones.get("easy") or self.hr_zones.get("z2"),
        )
