from datetime import datetime

URGENCY_WEIGHT = {"Routine": 10, "Moderate": 30, "High": 65, "Emergency": 100}

def estimate_wait_minutes(patient, now=None):
    now = now or datetime.now()
    try:
        registered = datetime.fromisoformat(patient["created_at"])
        return max(0, int((now - registered).total_seconds() // 60))
    except (ValueError, TypeError, KeyError):
        return 0

def calculate_priority_score(patient, now=None):
    """Transparent administrative queue score, not a clinical triage score."""
    urgency = URGENCY_WEIGHT.get(patient.get("urgency"), 10)
    waited = estimate_wait_minutes(patient, now)
    waiting_bonus = min(waited * 0.35, 25)
    return urgency + waiting_bonus

def agent_explanation(patient, now=None):
    urgency = patient.get("urgency", "Routine")
    waited = estimate_wait_minutes(patient, now)
    if urgency == "Emergency":
        return "Staff marked this case Emergency. Follow the hospital emergency protocol immediately; do not rely on this software to manage emergency care."
    if urgency == "High":
        return f"Staff marked this case High urgency. It receives a high queue weight; current waiting time is {waited} minute(s)."
    if waited >= 45:
        return f"This patient has waited {waited} minutes. The waiting-time adjustment raises their position."
    if urgency == "Moderate":
        return f"Moderate staff-assessed urgency with {waited} minute(s) waiting."
    return f"Routine staff-assessed urgency. Waiting-time adjustment is {waited} minute(s)."

def rank_waiting_patients(patients, now=None):
    ranked = []
    for patient in patients:
        item = dict(patient)
        item["priority_score"] = calculate_priority_score(item, now)
        ranked.append(item)
    return sorted(ranked, key=lambda p: (p["priority_score"], p["created_at"]), reverse=True)

def allocate_patients():
    """Assign ranked waiting patients to available doctors in the same specialty."""
    from database import get_patients, get_doctors, assign_doctor
    waiting = [p for p in get_patients() if p["status"] == "Waiting"]
    doctors = get_doctors()
    available = [d for d in doctors if d["status"] == "Available"]
    ranked = rank_waiting_patients(waiting)
    allocations = []
    for patient in ranked:
        doctor = next((d for d in available if d["specialty"] == patient["specialty"]), None)
        if doctor:
            assign_doctor(patient["id"], doctor["id"])
            available.remove(doctor)
            allocations.append(f'{patient["name"]} → Dr. {doctor["name"]}')
    if not allocations:
        return "No allocation made. Check whether matching specialty doctors are available."
    return "Allocation completed: " + "; ".join(allocations)
