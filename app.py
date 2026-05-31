# app.py
# Run: streamlit run app.py

import streamlit as st
import pandas as pd
from datetime import date, datetime

import database as db
import validation as val
from ai_service import predict_health_risk

# ── Page Config ──
st.set_page_config(
    page_title="Health Prediction App",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #f4f6fb;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a3c5e 0%, #1e5799 100%);
}
[data-testid="stSidebar"] * { color: #ddeeff !important; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.15) !important; }

/* Auth page wrapper */
.auth-outer {
    display: flex;
    justify-content: center;
    padding-top: 40px;
}
.auth-card {
    background: white;
    border-radius: 18px;
    padding: 44px 44px 36px;
    box-shadow: 0 8px 40px rgba(26,60,94,0.12);
    border: 1px solid #e2e8f5;
    width: 100%;
    max-width: 440px;
}
.auth-logo { text-align:center; margin-bottom:30px; }
.auth-logo .icon { font-size: 2.8rem; }
.auth-logo h1 {
    font-family: 'Sora', sans-serif;
    font-size: 1.55rem;
    color: #1a3c5e;
    margin: 8px 0 4px;
}
.auth-logo p { color: #7a8fa6; font-size: 0.87rem; margin:0; }
.auth-tab-label {
    text-align:center;
    font-size: 0.82rem;
    color: #7a8fa6;
    margin-top: 18px;
}

/* Top header */
.top-bar {
    background: linear-gradient(90deg, #1a3c5e, #1e5799);
    border-radius: 14px;
    padding: 16px 26px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
}
.top-bar h2 {
    font-family:'Sora',sans-serif;
    color:white; font-size:1.25rem;
    margin:0;
}
.top-bar .sub { color:#a8c8e8; font-size:0.82rem; margin-top:3px; }
.user-pill {
    background:rgba(255,255,255,0.15);
    border-radius:20px;
    padding:6px 16px;
    color:white !important;
    font-size:0.85rem;
    font-weight:600;
}

/* Page titles */
.pg-title {
    font-family:'Sora',sans-serif;
    font-size:1.25rem; font-weight:700;
    color:#1a3c5e; margin-bottom:4px;
}
.pg-sub { color:#7a8fa6; font-size:0.87rem; margin-bottom:20px; }

/* Section label inside form */
.form-section {
    font-weight:600; color:#1a3c5e;
    font-size:0.9rem; margin-bottom:6px;
    padding-bottom:4px;
    border-bottom: 2px solid #e8eef8;
}

/* Metric cards */
.metric-row { display:flex; gap:12px; flex-wrap:wrap; margin-bottom:20px; }
.mcard {
    flex:1; min-width:120px;
    border-radius:12px; padding:14px 18px;
    border-left:4px solid;
}
.mcard.blue   { background:#eff6ff; border-color:#1e5799; }
.mcard.green  { background:#f0fdf4; border-color:#16a34a; }
.mcard.yellow { background:#fefce8; border-color:#ca8a04; }
.mcard.red    { background:#fff1f2; border-color:#dc2626; }
.mcard .ml { font-size:0.7rem; color:#7a8fa6; text-transform:uppercase; letter-spacing:.06em; }
.mcard .mv { font-size:1.45rem; font-weight:700; color:#1a3c5e; }

/* Prediction result */
.pred {
    border-radius:12px; padding:16px 20px;
    text-align:center; font-size:1rem;
    font-weight:600; margin-top:12px;
    border:1.5px solid;
}
.pred.low    { background:#f0fdf4; color:#166534; border-color:#86efac; }
.pred.medium { background:#fefce8; color:#854d0e; border-color:#fde047; }
.pred.high   { background:#fff1f2; color:#991b1b; border-color:#fca5a5; }

/* Buttons */
.stButton>button {
    border-radius:10px !important;
    font-weight:600 !important;
    transition: all .18s !important;
}
.stButton>button:hover {
    transform:translateY(-2px) !important;
    box-shadow:0 5px 16px rgba(30,87,153,0.2) !important;
}

/* Inputs */
.stTextInput>div>div>input,
.stNumberInput>div>div>input {
    border-radius:8px !important;
    border:1.5px solid #d1dbe8 !important;
}
.stTextInput>div>div>input:focus,
.stNumberInput>div>div>input:focus {
    border-color:#1e5799 !important;
    box-shadow:0 0 0 3px rgba(30,87,153,0.1) !important;
}
.stAlert { border-radius:10px !important; }
            /* ── Auth page background ── */
.auth-bg {
    min-height: 100vh;
    background: linear-gradient(135deg, #e8f0fe 0%, #f0f7ff 50%, #e8f4fd 100%);
}

/* ── Auth card ── */
.auth-card {
    background: white;
    border-radius: 20px;
    padding: 20px 32px 20px;
    box-shadow: 0 12px 48px rgba(26,60,94,0.13), 0 2px 8px rgba(26,60,94,0.06);
    border: 1px solid #e2eaf5;
    width: 100%;
    max-width: 380px;
    margin: 0 auto;
}

/* ── Logo section ── */
.auth-logo { text-align:center; margin-bottom:32px; }
.auth-logo .badge-ring {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 72px; height: 72px;
    background: linear-gradient(135deg, #1a3c5e, #1e5799);
    border-radius: 50%;
    font-size: 2rem;
    margin-bottom: 16px;
    box-shadow: 0 6px 20px rgba(30,87,153,0.3);
}
.auth-logo h1 {
    font-family: 'Sora', sans-serif;
    font-size: 1.6rem;
    color: #1a3c5e;
    margin: 0 0 6px;
    font-weight: 800;
}
.auth-logo p { color:#7a8fa6; font-size:0.88rem; margin:0; }

/* ── Divider text ── */
.auth-divider {
    text-align:center;
    color:#b0bec5;
    font-size:0.8rem;
    margin: 8px 0 4px;
    position:relative;
}
.auth-divider::before, .auth-divider::after {
    content:'';
    position:absolute;
    top:50%; width:38%;
    height:1px;
    background:#e8eef5;
}
.auth-divider::before { left:0; }
.auth-divider::after  { right:0; }

/* ── Info strip ── */
.info-strip {
    background: #f0f5ff;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 0.82rem;
    color: #3d5a80;
    text-align: center;
    margin-top: 16px;
    border: 1px solid #d4e2f8;
}
.info-strip strong { color: #1a3c5e; }
            .auth-logo .badge-ring {
    animation: float 3s ease-in-out infinite;
}

@keyframes float {
    0% {
        transform: translateY(0px);
    }

    50% {
        transform: translateY(-10px);
    }

    100% {
        transform: translateY(0px);
    }
}
</style>
""", unsafe_allow_html=True)

# ── Init ──
db.init_db()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None


# ════════════════════════════════════════════
# AUTH PAGE
# ════════════════════════════════════════════
def show_auth():
    # Full page background color
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #e8f0fe 0%, #f0f7ff 60%, #e8f4fd 100%);
    }
    [data-testid="stHeader"] { background: transparent; }
    </style>
    """, unsafe_allow_html=True)

    # Top spacing
    st.markdown("<div style='margin-top: 30px'></div>", unsafe_allow_html=True)

    # Center column
    _, col, _ = st.columns([1, 1.4, 1])

    with col:
        # Logo card header
        st.markdown("""
        <div class="auth-card">
            <div class="auth-logo">
                <div class="badge-ring">🩺</div>
                <h1>Health Prediction</h1>
                <p></p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Tabs
        tab_login, tab_signup = st.tabs(["🔑  Sign In", "📝  Create Account"])

        # ── LOGIN ──
        with tab_login:
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
                login_btn = st.form_submit_button(
                    "Sign In →", use_container_width=True, type="primary"
                )

            if login_btn:
                if not username or not password:
                    st.error("⚠️ Please fill in all fields.")
                else:
                    user = db.verify_login(username, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password.")

            st.markdown("""
            <div class="info-strip">
                Don't have an account? Switch to <strong>Create Account</strong> tab above.
            </div>
            """, unsafe_allow_html=True)

        # ── SIGN UP ──
        with tab_signup:
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            with st.form("signup_form"):
                s_name     = st.text_input("Full Name",        placeholder="e.g. Enter Full Name")
                s_username = st.text_input("Username",         placeholder="e.g. Enter Username")
                col_a, col_b = st.columns(2)
                with col_a:
                    s_pass    = st.text_input("Password",         type="password", placeholder="Min 6 chars")
                with col_b:
                    s_confirm = st.text_input("Confirm Password", type="password", placeholder="Re-enter")
                st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
                signup_btn = st.form_submit_button(
                    "Create Account →", use_container_width=True, type="primary"
                )

            if signup_btn:
                if not all([s_name, s_username, s_pass, s_confirm]):
                    st.error("⚠️ Please fill in all fields.")
                elif len(s_pass) < 6:
                    st.error("⚠️ Password must be at least 6 characters.")
                elif s_pass != s_confirm:
                    st.error("❌ Passwords do not match.")
                else:
                    ok, msg = db.register_user(s_name, s_username, s_pass)
                    if ok:
                        st.success("✅ Account created! Please sign in using the Sign In tab.")
                    else:
                        st.error(f"❌ {msg}")


# ════════════════════════════════════════════
# MAIN APP
# ════════════════════════════════════════════
def show_app():
    user = st.session_state.user

    # Sidebar
    with st.sidebar:
        st.markdown("## 🩺 Health Prediction")
        st.markdown("*AI-powered patient risk system*")
        st.markdown("---")
        menu = st.radio("Menu", [
            "➕ Add Patient",
            "📋 View Patients",
            "✏️ Update Patient",
            "🗑️ Delete Patient"
        ], label_visibility="collapsed")
        st.markdown("---")
        st.markdown(f"👤 **{user['name']}**")
        st.markdown(f"`@{user['username']}`")
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()

    # Top bar
    st.markdown(f"""
    <div class="top-bar">
        <div>
            <h2>🩺 Health Prediction Application</h2>
            <div class="sub">AI-powered patient health risk management</div>
        </div>
        <div class="user-pill">👤 {user['name']}</div>
    </div>
    """, unsafe_allow_html=True)

    if   menu == "➕ Add Patient":    page_add()
    elif menu == "📋 View Patients":  page_view()
    elif menu == "✏️ Update Patient": page_update()
    elif menu == "🗑️ Delete Patient": page_delete()


# ════════════════════════════════════════════
# PAGE: Add Patient
# ════════════════════════════════════════════
def page_add():
    st.markdown('<div class="pg-title">➕ Add New Patient</div>', unsafe_allow_html=True)
    st.markdown('<div class="pg-sub">Enter patient details — ML model will auto-predict health risk.</div>', unsafe_allow_html=True)

    with st.form("add_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="form-section">Personal Information</div>', unsafe_allow_html=True)
            full_name = st.text_input("Full Name *",     placeholder="e.g. Enter Full Name")
            dob       = st.date_input("Date of Birth *", value=date(1995, 1, 1), max_value=date.today())
            email     = st.text_input("Email *",         placeholder="e.g. user@example.com")

        with col2:
            st.markdown('<div class="form-section">Blood Test Values</div>', unsafe_allow_html=True)
            glucose     = st.number_input("Glucose (mg/dL) *",     min_value=0.0, step=0.1, format="%.1f")
            haemoglobin = st.number_input("Haemoglobin (g/dL) *",  min_value=0.0, step=0.1, format="%.1f")
            cholesterol = st.number_input("Cholesterol (mg/dL) *", min_value=0.0, step=0.1, format="%.1f")

        submitted = st.form_submit_button("🔍 Predict & Save Patient", use_container_width=True, type="primary")

        if submitted:
            is_valid, errors = val.validate_patient_form(
                full_name, dob, email, glucose, haemoglobin, cholesterol
            )
            if not is_valid:
                for e in errors:
                    st.error(f"❌ {e}")
            else:
                prediction = predict_health_risk(glucose, haemoglobin, cholesterol)
                db.add_patient(full_name.strip(), str(dob),
                               email.strip().lower(),
                               glucose, haemoglobin, cholesterol, prediction)

                css = ("low" if "Low" in prediction
                       else "medium" if "Medium" in prediction else "high")
                icon = "🟢" if "Low" in prediction else "🟡" if "Medium" in prediction else "🔴"

                st.success(f"✅ Patient **{full_name.strip()}** saved successfully!")
                st.markdown(
                    f'<div class="pred {css}">{icon} AI Prediction: <strong>{prediction}</strong></div>',
                    unsafe_allow_html=True
                )


# ════════════════════════════════════════════
# PAGE: View Patients
# ════════════════════════════════════════════
def page_view():
    st.markdown('<div class="pg-title">📋 All Patient Records</div>', unsafe_allow_html=True)

    df = db.get_all_patients()

    if df.empty:
        st.info("📭 No records found. Add a patient to get started.")
        return

    total  = len(df)
    low    = len(df[df["remarks"].str.contains("Low",    na=False)])
    medium = len(df[df["remarks"].str.contains("Medium", na=False)])
    high   = len(df[df["remarks"].str.contains("High",   na=False)])

    st.markdown(f"""
    <div class="metric-row">
        <div class="mcard blue">
            <div class="ml">Total</div><div class="mv">{total}</div>
        </div>
        <div class="mcard green">
            <div class="ml">🟢 Low Risk</div><div class="mv">{low}</div>
        </div>
        <div class="mcard yellow">
            <div class="ml">🟡 Medium Risk</div><div class="mv">{medium}</div>
        </div>
        <div class="mcard red">
            <div class="ml">🔴 High Risk</div><div class="mv">{high}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    search = st.text_input("🔍 Search by name or email")
    if search:
        mask = (
            df["full_name"].str.contains(search, case=False, na=False) |
            df["email"].str.contains(search, case=False, na=False)
        )
        df = df[mask]
        if df.empty:
            st.warning(f"No records match '{search}'.")
            return

    # Rename columns for display — must match exact DB columns
    df = df.rename(columns={
        "id":            "ID",
        "full_name":     "Full Name",
        "date_of_birth": "Date of Birth",
        "email":         "Email",
        "glucose":       "Glucose",
        "haemoglobin":   "Haemoglobin",
        "cholesterol":   "Cholesterol",
        "remarks":       "Remarks",
    })
    st.dataframe(df, use_container_width=True, hide_index=True)


# ════════════════════════════════════════════
# PAGE: Update Patient
# ════════════════════════════════════════════
def page_update():
    st.markdown('<div class="pg-title">✏️ Update Patient Record</div>', unsafe_allow_html=True)
    st.markdown('<div class="pg-sub">Select a patient — ML model re-predicts with updated blood values.</div>', unsafe_allow_html=True)

    df = db.get_all_patients()
    if df.empty:
        st.info("📭 No records to update.")
        return

    selected_id = st.selectbox(
        "Select Patient",
        df["id"].tolist(),
        format_func=lambda pid: f"ID {pid}  —  {df[df['id']==pid]['full_name'].values[0]}"
    )
    patient = db.get_patient_by_id(selected_id)
    if not patient:
        st.error("Patient not found.")
        return

    with st.form("update_form"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="form-section">Personal Information</div>', unsafe_allow_html=True)
            u_name  = st.text_input("Full Name *",     value=patient["full_name"])
            u_dob   = st.date_input("Date of Birth *", value=datetime.strptime(patient["date_of_birth"], "%Y-%m-%d").date())
            u_email = st.text_input("Email *",         value=patient["email"])
        with col2:
            st.markdown('<div class="form-section">Blood Test Values</div>', unsafe_allow_html=True)
            u_glucose     = st.number_input("Glucose *",     value=float(patient["glucose"]),     step=0.1, format="%.1f")
            u_haemoglobin = st.number_input("Haemoglobin *", value=float(patient["haemoglobin"]), step=0.1, format="%.1f")
            u_cholesterol = st.number_input("Cholesterol *", value=float(patient["cholesterol"]), step=0.1, format="%.1f")

        st.info(f"📌 Current Prediction: **{patient['remarks']}**")
        if st.form_submit_button("💾 Update & Re-Predict", use_container_width=True, type="primary"):
            is_valid, errors = val.validate_patient_form(
                u_name, u_dob, u_email, u_glucose, u_haemoglobin, u_cholesterol
            )
            if not is_valid:
                for e in errors:
                    st.error(f"❌ {e}")
            else:
                new_pred = predict_health_risk(u_glucose, u_haemoglobin, u_cholesterol)
                db.update_patient(
                    selected_id,
                    u_name.strip(), str(u_dob), u_email.strip().lower(),
                    u_glucose, u_haemoglobin, u_cholesterol, new_pred
                )
                st.success(f"✅ Patient ID {selected_id} updated!")
                st.info(f"🤖 New Prediction: **{new_pred}**")


# ════════════════════════════════════════════
# PAGE: Delete Patient
# ════════════════════════════════════════════
def page_delete():
    st.markdown('<div class="pg-title">🗑️ Delete Patient Record</div>', unsafe_allow_html=True)
    st.markdown('<div class="pg-sub">⚠️ This action is permanent and cannot be undone.</div>', unsafe_allow_html=True)

    df = db.get_all_patients()
    if df.empty:
        st.info("📭 No records to delete.")
        return

    selected_id = st.selectbox(
        "Select Patient",
        df["id"].tolist(),
        format_func=lambda pid: f"ID {pid}  —  {df[df['id']==pid]['full_name'].values[0]}"
    )
    patient = db.get_patient_by_id(selected_id)
    if patient:
        detail = pd.DataFrame([patient]).rename(columns={
            "id":"ID","full_name":"Full Name","date_of_birth":"Date of Birth",
            "email":"Email","glucose":"Glucose","haemoglobin":"Haemoglobin",
            "cholesterol":"Cholesterol","remarks":"Remarks"
        })
        st.dataframe(detail, use_container_width=True, hide_index=True)
        st.warning(f"⚠️ Deleting **{patient['full_name']}** (ID: {selected_id}) permanently.")
        if st.checkbox("✅ I confirm this deletion."):
            if st.button("🗑️ Delete Patient", type="primary", use_container_width=True):
                db.delete_patient(selected_id)
                st.success(f"✅ Deleted successfully.")
                st.rerun()


# ════════════════════════════════════════════
# ROUTER
# ════════════════════════════════════════════
if not st.session_state.logged_in:
    show_auth()
else:
    show_app()