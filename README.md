# Running Performance Analytics + Training Planner Architecture

Aplikasi ini dirancang seperti kombinasi Runalyze, Intervals.icu, Garmin Coach, dan AI Running Coach.

Core utama:

1. **Analytics Engine**: membaca aktivitas lari, menghitung metrik performa, load, zone, race prediction, recovery.
2. **Training Planner Engine**: membuat program latihan berdasarkan metode populer dunia seperti Norwegian Single Threshold, Jack Daniels, 80/20, Hansons, Pfitzinger-lite, dan Base Building.
3. **Adaptive Coach Engine**: menyesuaikan latihan berdasarkan hasil aktual, HRV, RHR, sleep, fatigue, dan compliance.
4. **AI Coach Layer**: menghasilkan insight bahasa natural untuk user.

---

## High Level Architecture

```text
User Web/Mobile App
        |
        v
Frontend: Next.js / React Native
        |
        v
Backend API: FastAPI
        |
        +--------------------------+
        |                          |
        v                          v
PostgreSQL / Supabase        File Storage
Activities, Plans, Zones     FIT/GPX/TCX files
        |
        v
Python Engine Layer
        |
        +--> Analytics Engine
        +--> Race Predictor
        +--> Training Planner
        +--> Method Selector
        +--> Adaptive Coach
        +--> AI Insight Generator
```

---

## Recommended Tech Stack

### MVP

- Frontend: Next.js + Tailwind + Recharts
- Backend: FastAPI
- Database: Supabase PostgreSQL
- Storage: Supabase Storage
- Engine: Python package in this repository
- Deployment: Vercel + Railway/Render/Fly.io

### Scale-up

- Queue: Redis + Celery/RQ
- Time-series data: TimescaleDB or ClickHouse
- Background jobs: Celery worker
- AI Coach: OpenAI/LLM service with structured context

---

## Main User Flow

```text
1. User creates profile
2. User inputs:
   - current weekly mileage
   - available training days
   - target race
   - target time/pace
   - race date or preparation length
   - injury risk
   - HR max / resting HR / LTHR if available
3. Engine estimates current fitness and target feasibility
4. Engine selects best method
5. Engine builds weekly plan
6. User uploads completed activities
7. Analytics engine scores completion
8. Adaptive coach adjusts next week
```

---

## Training Methods Included

- Base Building
- 80/20 Endurance
- Norwegian Single Threshold
- Jack Daniels-inspired
- Hansons-inspired
- Pfitzinger-lite

This is not a copy of proprietary plans. It is a rule-based implementation inspired by widely known training principles.

---

## Install

```bash
pip install -r requirements.txt
python examples/generate_plan.py
```

---

## API Example

```bash
uvicorn running_coach.api.main:app --reload
```

POST `/plans/generate`

```json
{
  "runner_id": "alfian",
  "age": 24,
  "current_weekly_km": 35,
  "peak_weekly_km": 50,
  "training_days_per_week": 5,
  "race_type": "half_marathon",
  "target_time_minutes": 110,
  "race_date": "2026-10-04",
  "current_5k_minutes": 25.5,
  "hr_max": 206,
  "hr_rest": 49,
  "lthr": 187,
  "injury_risk": "medium",
  "preferred_long_run_day": "sunday"
}
```

---

## Output

The engine returns:

- selected training method
- feasibility score
- week-by-week structure
- day-by-day sessions
- target pace zones
- target HR zones
- explanation
- warnings
