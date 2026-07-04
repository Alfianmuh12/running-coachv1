from running_coach.methods.base import TrainingMethod
from running_coach.schemas.plans import Workout


class JackDanielsInspired(TrainingMethod):
    name = "Jack Daniels-inspired"

    def build_week(self, week, target_km, total_weeks):
        focus = "VDOT-style balance: easy, threshold, interval, long run"
        lr = target_km * 0.27
        t_km = target_km * 0.14
        i_km = target_km * 0.12
        easy_km = (target_km - lr - t_km - i_km) / max(1, self.profile.training_days_per_week - 3)
        workouts = [
            self.rest(week, "monday"),
            Workout(week=week, day="tuesday", type="interval", title="I Pace Intervals",
                    description="Pemanasan, lalu 5x3 menit keras terkontrol, recovery jogging sama durasi, cooling down.",
                    target_distance_km=round(i_km, 1), target_pace=self.pace_zones.get("interval"),
                    target_hr=self.hr_zones.get("vo2") or self.hr_zones.get("z4"), priority="high"),
            self.easy(week, "wednesday", easy_km),
            Workout(week=week, day="thursday", type="threshold", title="T Pace Tempo",
                    description="Tempo/threshold 20-30 menit total. Harus stabil dan tidak sprint.",
                    target_distance_km=round(t_km, 1), target_pace=self.pace_zones.get("threshold"),
                    target_hr=self.hr_zones.get("threshold"), priority="high"),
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
