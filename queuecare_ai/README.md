# QueueCare AI — Intelligent Hospital Queue Management Agent

An educational Python AI-agent prototype for hospital queue prioritization and specialty-based doctor allocation.

## Features
- Patient registration with staff-assessed urgency and required specialty
- Explainable queue priority score using urgency and elapsed waiting time
- Automatic ranking of waiting patients
- Doctor allocation based on specialty and availability
- Patient workflow: Waiting → Assigned → In Consultation → Completed
- Doctor availability controls
- Dashboard metrics and queue visualization
- SQLite persistence
- Demo patient records
- No paid API key required

## Safety and scope
This is an administrative classroom prototype. It does not diagnose, assess symptoms, determine clinical severity, or replace professional triage. Urgency is entered by authorized clinical staff. Emergency cases must follow the hospital's emergency protocol immediately. Human staff must review and may override all allocations. Use fictional data for demonstrations.

## Run locally
Requires Python 3.9+.

```bash
cd queuecare_ai
python -m venv .venv

# Windows
.venv\\Scripts\\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, normally http://localhost:8501.

## Project files
- `app.py`: Streamlit dashboard, registration, queue and doctor screens
- `agent.py`: priority scoring, ranking, explanation and allocation
- `database.py`: SQLite database and data operations
- `requirements.txt`: Python dependencies

## Agent decision cycle
1. **Perceive:** reads patient queue records, staff-entered urgency, specialty, registration time and doctor availability.
2. **Analyse:** computes an explainable administrative priority score.
3. **Decide:** ranks waiting patients and finds a matching available doctor.
4. **Act:** assigns patients to doctors when the operator runs the allocation cycle.
5. **Feedback:** status changes and doctor availability updates affect the next allocation cycle.

## Priority formula
`Priority score = urgency weight + waiting-time bonus`

Urgency weights: Routine 10, Moderate 30, High 65, Emergency 100.
Waiting-time bonus: `min(waiting_minutes × 0.35, 25)`.

This is a demonstration policy, not a medically validated triage formula. Clinical staff must determine urgency and manage emergency care.

## Suggested demo
1. Click **Load sample patients** in the sidebar.
2. Open **Overview** and review the waiting room.
3. Open **Queue & Allocation** and click **Run AI allocation**.
4. Observe that patients are only matched with available doctors in the same specialty.
5. Start a consultation; the doctor becomes Busy.
6. Complete the visit; the doctor becomes Available again.
7. Register another patient and run allocation again.

## GitHub
Create a new public repository and upload the project files. Do not upload the generated `queuecare.db` database or real patient information.
