from running_coach.methods.base import TrainingMethod
from running_coach.schemas.plans import Workout


class PfitzingerLite(TrainingMethod):
    name = "Pfitzinger-inspired Lite"

    def build_week(self, week, target_km, total_weeks):
        focus = "Aerobic endurance, medium-long run, threshold, race-specific long run"
        lr = target_km * 0.30
        mlr = target_km * 0.20
        threshold_km = target_km * 0.13
        easy_km = (target_km - lr - mlr - threshold_km) / max(1, self.profile.training_days_per_week - 3)
        workouts = [
            self.rest(week, "monday"),
            Workout(week=week, day="tuesday", type="threshold", title="Lactate Threshold",
                    description="Cruise interval atau tempo 20-35 menit total di threshold terkontrol.",
                    target_distance_km=round(threshold_km, 1), target_pace=self.pace_zones.get("threshold"),
                    target_hr=self.hr_zones.get("threshold"), priority="high"),
            self.easy(week, "wednesday", easy_km),
            Workout(week=week, day="thursday", type="medium_long", title="Medium Long Run",
                    description="Medium-long run easy to steady. Jangan menjadi race effort.",
                    target_distance_km=round(mlr, 1), target_pace=self.pace_zones.get("steady"),
                    target_hr=self.hr_zones.get("steady") or self.hr_zones.get("z3"), priority="high"),
            self.rest(week, "friday"),
            self.easy(week, "saturday", easy_km),
            self.long_run(week, "sunday", lr),
        ]
        return focus, self._limit_days(workouts)

    def _limit_days(self, workouts):
        run_count = 0
        out = []
        for w in workouts:
            if w.type != "rest": run_count += 1
            if w.type == "rest" or run_count <= self.profile.training_days_per_week:
                out.append(w)
        return out
