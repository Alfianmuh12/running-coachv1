# Full Architecture

See README for overview. This document contains implementation architecture.

## Modules

```text
running_coach/
  schemas/         Pydantic schemas
  core/            planner, selector, feasibility, zones, adaptive logic
  methods/         training method implementations
  api/             FastAPI routes
examples/          runnable samples
```

## Database Tables

Use PostgreSQL/Supabase:

```sql
users(id, email, created_at)
runner_profiles(user_id, age, hr_max, hr_rest, lthr, current_weekly_km, peak_weekly_km, injury_risk)
activities(id, user_id, activity_date, distance_km, duration_sec, avg_hr, max_hr, avg_pace_sec_per_km, rpe, source)
activity_samples(id, activity_id, sample_time, lat, lon, heart_rate, pace_sec_per_km, cadence, elevation_m, power_w)
training_plans(id, user_id, race_type, target_time_minutes, race_date, method, feasibility_score)
planned_workouts(id, plan_id, week_number, day_name, workout_type, title, description, target_distance_km, target_pace_min, target_hr_zone, priority)
readiness_logs(id, user_id, date, hrv_ms, rhr, sleep_hours, fatigue, soreness)
```

## Planning Pipeline

```text
Input Profile
  -> estimate preparation weeks
  -> estimate feasibility
  -> select method
  -> create weekly mileage progression
  -> generate day-by-day workouts
  -> apply safety constraints
  -> return JSON plan
```

## Adaptive Pipeline

```text
Planned Workout + Completed Workout + Readiness
  -> compare distance, HR, pace, RPE
  -> detect overload/underload
  -> adjust next workout intensity or volume
```
