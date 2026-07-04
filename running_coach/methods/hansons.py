from running_coach.methods.base import TrainingMethod
from running_coach.schemas.plans import Workout


class HansonsLite(TrainingMethod):
    name = "Hansons-inspired Lite"

    def build_week(self, week, target_km, total_weeks):
        focus = "Cumulative fatigue, race-specific tempo, moderate long run"
        lr = target_km * 0.25
        tempo_km = target_km * 0.18
        strength_km = target_km * 0.13
        easy_km = (target_km - lr - tempo_km - strength_km) / max(1, self.profile.training_days_per_week - 3)
        workouts = [
            self.easy(week, "monday", easy_km),
            Workout(week=week, day="tuesday", type="strength", title="Strength Repeats",
                    description="Repetisi 800m-1600m di pace sekitar 10K-HM, recovery pendek.",
                    target_distance_km=round(strength_km, 1), target_pace=self.pace_zones.get("threshold"),
                    target_hr=self.hr_zones.get("threshold"), priority="high"),
            self.easy(week, "wednesday", easy_km),
            Workout(week=week, day="thursday", type="race_tempo", title="Race Pace Tempo",
                    description="Tempo di sekitar target race pace. Fokus rhythm dan fueling.",
                    target_distance_km=round(tempo_km, 1), target_pace=self.pace_zones.get("race"),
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
