import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from running_coach.core.adaptive import adapt_next_workout

planned = {"type": "threshold", "target_distance_km": 9}
completed = {"completed": True, "distance_km": 9, "avg_hr": 183, "rpe": 9}
readiness = {"hrv_status": "normal", "rhr_delta": 2, "sleep_hours": 6.5}

print(adapt_next_workout(planned, completed, readiness))
