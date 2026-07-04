from running_coach.methods.base import TrainingMethod
from running_coach.schemas.plans import Workout


class NorwegianSingleThreshold(TrainingMethod):
    name = "Norwegian Single Threshold"

    def build_week(self, week, target_km, total_weeks):
        focus = "Threshold development with controlled lactate-style intensity"
        lr = target_km * 0.28
        threshold_km = target_km * 0.18
        easy_km = (target_km - lr - threshold_km) / max(1, self.profile.training_days_per_week - 2)
        threshold_desc = (
            "Single threshold terkontrol: 4-6x6 menit atau 3x10 menit. "
            "Rasa comfortably hard, jangan sampai brutal. Idealnya sekitar LTHR bawah-menengah."
        )
        workouts = [
            self.rest(week, "monday"),
            Workout(week=week, day="tuesday", type="threshold", title="Single Threshold",
                    description=threshold_desc, target_distance_km=round(threshold_km, 1),
                    target_pace=self.pace_zones.get("threshold"), target_hr=self.hr_zones.get("threshold"), priority="high"),
            self.easy(week, "wednesday", easy_km),
            self.easy(week, "thursday", easy_km),
            self.strides(week, "friday", easy_km),
            self.easy(week, "saturday", easy_km),
            self.long_run(week, "sunday", lr),
        ]
        return focus, self._limit_days(workouts)

    def _limit_days(self, workouts):
        run_count = 0
        out = []
        for w in workouts:
            if w.type != "rest":
                run_count += 1
            if w.type == "rest" or run_count <= self.profile.training_days_per_week:
                out.append(w)
        return out
