import streamlit as st
import pandas as pd
from datetime import datetime
from database import init_db, add_patient, get_patients, get_doctors, update_patient, update_doctor, seed_doctors, load_demo_patients
from agent import rank_waiting_patients, allocate_patients, estimate_wait_minutes, agent_explanation

st.set_page_config(page_title="QueueCare AI | Hospital Operations", page_icon="🏥", layout="wide")
init_db()
seed_doctors()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:linear-gradient(135deg,#081323 0%,#0d1c30 58%,#10253a 100%);color:#edf4fb}
[data-testid="stSidebar"]{background:#0b192a;border-right:1px solid #253d55}
.block-container{padding-top:1.8rem;max-width:1500px}
h1,h2,h3{font-family:'Manrope',sans-serif;color:#f4f8ff}
.hero{background:linear-gradient(110deg,#123e54,#15576a 55%,#244c70);padding:26px 30px;border-radius:21px;border:1px solid #36728a;margin-bottom:22px;box-shadow:0 15px 40px #020b1766}
.kicker{font-size:11px;letter-spacing:2px;color:#a9dce7;font-weight:800}
.hero-title{font-family:'Manrope';font-size:31px;font-weight:800;color:#fff;margin:4px 0}
.hero-sub{font-size:14px;color:#d0e5ef}
.metric{background:#11253b;border:1px solid #29445e;border-radius:16px;padding:17px 19px;min-height:108px}
.metric-label{font-size:11px;letter-spacing:1px;color:#9db5cb;font-weight:800}
.metric-value{font-family:'Manrope';font-size:29px;font-weight:800;color:#f4f8ff;margin-top:5px}
.metric-note{font-size:11px;color:#8da9c2}
.panel{background:#11253b;border:1px solid #29445e;border-radius:16px;padding:18px 20px;margin-bottom:14px}
.patient{background:#142b43;border:1px solid #2b4b68;border-radius:13px;padding:13px 15px;margin:8px 0}
.patient-name{font-weight:700;color:#f1f7ff;font-size:15px}
.muted{font-size:12px;color:#9db5cb}
.agent{background:#123a43;border:1px solid #28636a;border-left:4px solid #55d6b4;border-radius:13px;padding:15px 17px;color:#e4fff8}
div.stButton>button{border-radius:10px;font-weight:700}
div[data-testid="stForm"]{background:#11253b;padding:16px;border:1px solid #29445e;border-radius:14px}
hr{border-color:#29445e}
</style>
""", unsafe_allow_html=True)

patients = get_patients()
doctors = get_doctors()
waiting = [p for p in patients if p["status"] == "Waiting"]
assigned = [p for p in patients if p["status"] == "Assigned"]
consulting = [p for p in patients if p["status"] == "In Consultation"]
completed = [p for p in patients if p["status"] == "Completed"]

st.sidebar.markdown("## 🏥 QueueCare AI")
st.sidebar.caption("Hospital queue intelligence")
page = st.sidebar.radio("Navigation", ["Overview", "Patient Registration", "Queue & Allocation", "Doctors"])
st.sidebar.markdown("---")

st.markdown("""
<div class="hero">
 <div class="kicker">INTELLIGENT HOSPITAL OPERATIONS AGENT</div>
 <div class="hero-title">QueueCare <span style="color:#9ce6df">AI</span> 🏥</div>
 <div class="hero-sub">Smarter patient prioritization · Specialty-based doctor allocation · Live queue coordination</div>
</div>
""", unsafe_allow_html=True)

if page == "Overview":
    c1,c2,c3,c4,c5 = st.columns(5)
    for col,label,value,note in [
        (c1,"WAITING",len(waiting),"Awaiting allocation"),
        (c2,"ASSIGNED",len(assigned),"Doctor allocated"),
        (c3,"IN CONSULTATION",len(consulting),"Currently being seen"),
        (c4,"COMPLETED",len(completed),"Consultations finished"),
        (c5,"DOCTORS AVAILABLE",sum(d["status"]=="Available" for d in doctors),"Ready for patients")
    ]:
        col.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',unsafe_allow_html=True)
    st.markdown("")
    left,right = st.columns([1.15,.85],gap="large")
    with left:
        st.markdown("### 🤖 Agent status")
        ranked = rank_waiting_patients(waiting)
        if ranked:
            top = ranked[0]
            st.markdown(f'<div class="agent"><b>Next patient to prioritize</b><div style="font-size:21px;font-weight:800;margin:5px 0">{top["name"]}</div><div style="font-size:13px">{agent_explanation(top)}</div><div class="muted" style="margin-top:8px">Priority score: {top["priority_score"]:.1f} · Specialty: {top["specialty"]}</div></div>',unsafe_allow_html=True)
        else:
            st.info("No patients are waiting. Register a patient to activate the agent.")
        st.markdown("### 📊 Queue snapshot")
        if patients:
            counts = pd.DataFrame({"Stage":["Waiting","Assigned","In Consultation","Completed"],"Patients":[len(waiting),len(assigned),len(consulting),len(completed)]})
            st.bar_chart(counts.set_index("Stage"), color="#55c8b5")
        else:
            st.caption("Queue statistics will appear when patients are registered.")
    with right:
        st.markdown("### ⏱️ Waiting room")
        if ranked:
            for p in ranked[:6]:
                wait = estimate_wait_minutes(p)
                st.markdown(f'<div class="patient"><div class="patient-name">{p["name"]}</div><div class="muted">{p["specialty"]} · {p["urgency"]} urgency · waiting {wait} min</div><div class="muted">Estimated priority score: {p["priority_score"]:.1f}</div></div>',unsafe_allow_html=True)
        else:
            st.info("The waiting room is clear.")
    st.markdown("---")
    st.markdown("### Recent patient activity")
    if patients:
        view = pd.DataFrame(patients)[["id","name","specialty","urgency","status","doctor_name","created_at"]]
        view.columns = ["Token","Patient","Specialty","Urgency","Status","Assigned doctor","Registered at"]
        st.dataframe(view, use_container_width=True, hide_index=True)
    else:
        st.info("No patient records yet. Visit Patient Registration or load sample patients.")

elif page == "Patient Registration":
    st.markdown("### 📝 Register a patient")
    st.info("Urgency must be assessed and entered by authorized clinical staff. QueueCare AI does not diagnose patients or determine medical severity.")
    with st.form("patient_form", clear_on_submit=True):
        a,b = st.columns(2)
        name = a.text_input("Patient name", placeholder="Enter a fictional/demo name")
        age = b.number_input("Age", min_value=0, max_value=120, value=25)
        c,d = st.columns(2)
        specialty = c.selectbox("Required specialty", ["General Medicine","Cardiology","Orthopedics","Pediatrics","Dermatology","Neurology"])
        urgency = d.selectbox("Staff-assessed urgency", ["Routine","Moderate","High","Emergency"])
        notes = st.text_area("Brief visit note (optional)", placeholder="Use non-sensitive demo text; avoid detailed medical records.")
        submitted = st.form_submit_button("Register patient", use_container_width=True)
        if submitted:
            if name.strip():
                add_patient(name.strip(), int(age), specialty, urgency, notes.strip())
                st.success("Patient registered. The agent can now evaluate queue priority.")
                st.rerun()
            else:
                st.error("Please enter a patient name.")
    st.markdown("### Registration guidelines")
    st.markdown("- Emergency cases must follow the hospital's emergency protocol immediately.\n- QueueCare is an administrative decision-support demo, not a clinical triage system.\n- Staff can override all queue decisions.")

elif page == "Queue & Allocation":
    st.markdown("### 🧠 Intelligent queue management")
    st.write("The agent ranks waiting patients using staff-entered urgency and elapsed waiting time, then matches them to available doctors with the required specialty.")
    col1,col2 = st.columns([1,2])
    with col1:
        st.markdown('<div class="panel"><b>Agent control</b><p class="muted">Run the prioritization and doctor-matching cycle.</p></div>',unsafe_allow_html=True)
        if st.button("⚡ Run AI allocation", type="primary", use_container_width=True):
            result = allocate_patients()
            st.session_state["last_allocation"] = result
            st.rerun()
        if st.session_state.get("last_allocation") is not None:
            st.success(st.session_state["last_allocation"])
    with col2:
        ranked = rank_waiting_patients(waiting)
        if ranked:
            rows = [{"Token":p["id"],"Patient":p["name"],"Urgency":p["urgency"],"Specialty":p["specialty"],"Wait (min)":estimate_wait_minutes(p),"Score":round(p["priority_score"],1)} for p in ranked]
            st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        else:
            st.info("No waiting patients to prioritize.")
    st.markdown("---")
    st.markdown("### Patient workflow")
    active = [p for p in patients if p["status"] in ("Assigned","In Consultation")]
    if active:
        for p in active:
            x,y = st.columns([3,1])
            x.markdown(f"**{p['name']}** · {p['specialty']} · {p['status']} · Dr. {p['doctor_name'] or 'Unassigned'}")
            if p["status"] == "Assigned":
                if y.button("Start consultation",key=f"start_{p['id']}",use_container_width=True):
                    update_patient(p["id"],"In Consultation")
                    st.rerun()
            else:
                if y.button("Complete visit",key=f"finish_{p['id']}",use_container_width=True):
                    update_patient(p["id"],"Completed")
                    st.rerun()
    else:
        st.caption("No patients are currently assigned or consulting.")
    st.markdown("### Waiting queue")
    if waiting:
        for p in rank_waiting_patients(waiting):
            st.markdown(f'<div class="patient"><div class="patient-name">#{p["id"]} · {p["name"]}</div><div class="muted">{p["urgency"]} urgency · {p["specialty"]} · waiting {estimate_wait_minutes(p)} min · score {p["priority_score"]:.1f}</div></div>',unsafe_allow_html=True)
    else:
        st.caption("No patients waiting.")

elif page == "Doctors":
    st.markdown("### 🩺 Doctor availability")
    st.caption("Change availability to simulate doctors becoming free or busy. Allocation only considers available doctors in the matching specialty.")
    for d in doctors:
        a,b,c = st.columns([2,2,1])
        a.markdown(f"**Dr. {d['name']}**")
        b.markdown(f"<span class='muted'>{d['specialty']} · {d['status']}</span>",unsafe_allow_html=True)
        new_status = "Busy" if d["status"] == "Available" else "Available"
        if c.button(f"Set {new_status}",key=f"doctor_{d['id']}"):
            update_doctor(d["id"],new_status)
            st.rerun()
    st.markdown("---")
    st.markdown("### Doctor allocation rules")
    st.markdown("1. A patient is matched only with a doctor in the required specialty.\n2. Only doctors marked Available can receive a patient.\n3. A doctor becomes Busy when a patient starts consultation.\n4. Completing a consultation makes that doctor Available again.")

st.markdown("---")
