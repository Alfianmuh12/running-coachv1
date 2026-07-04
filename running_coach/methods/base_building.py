from running_coach.methods.base import TrainingMethod


class BaseBuilding(TrainingMethod):
    name = "Base Building"

    def build_week(self, week, target_km, total_weeks):
        focus = "Aerobic base, consistency, low injury risk"
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        lr = target_km * 0.30
        remaining = target_km - lr
        runs = max(3, self.profile.training_days_per_week - 1)
        easy_km = remaining / runs
        workouts = []
        for day in days:
            if day == self.profile.preferred_long_run_day:
                workouts.append(self.long_run(week, day, lr))
            elif len([w for w in workouts if w.type != "rest"]) < self.profile.training_days_per_week:
                if day in ["wednesday"]:
                    workouts.append(self.strides(week, day, easy_km))
                else:
                    workouts.append(self.easy(week, day, easy_km))
            else:
                workouts.append(self.rest(week, day))
        return focus, workouts
