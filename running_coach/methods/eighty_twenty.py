from running_coach.methods.base import TrainingMethod
from running_coach.schemas.plans import Workout


class EightyTwenty(TrainingMethod):
    name = "80/20 Endurance"

    def build_week(self, week, target_km, total_weeks):
        focus = "80% easy volume, 20% quality"
        lr = target_km * 0.30
        quality_km = target_km * 0.16
        easy_km = (target_km - lr - quality_km) / max(1, self.profile.training_days_per_week - 2)
        workouts = [
            self.rest(week, "monday"),
            Workout(week=week, day="tuesday", type="quality", title="Controlled Intervals",
                    description="Pemanasan, lalu 6x2 menit hard terkontrol, recovery 2 menit easy, cooling down.",
                    target_distance_km=round(quality_km, 1), target_pace=self.pace_zones.get("interval"),
                    target_hr=self.hr_zones.get("vo2") or self.hr_zones.get("z4"), priority="high"),
            self.easy(week, "wednesday", easy_km),
            self.easy(week, "thursday", easy_km),
            self.rest(week, "friday"),
            self.strides(week, "saturday", easy_km),
            self.long_run(week, "sunday", lr),
        ]
        return focus, self._trim(workouts)

    def _trim(self, workouts):
        keep_runs = self.profile.training_days_per_week
        out = []
        run_count = 0
        for w in workouts:
            if w.type != "rest":
                run_count += 1
            if w.type == "rest" or run_count <= keep_runs:
                out.append(w)
        return out
