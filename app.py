# app.py — CivicReport Pro | Main entry point
# Run: streamlit run app.py

import os, streamlit as st
from PIL import Image
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from database import (init_db, register_user, login_user,
                      insert_complaint, get_complaints,
                      update_status, get_stats,
                      insert_feedback, get_feedback)
from categorizer import categorize

# ── Init ───────────────────────────────────────────────────────────────────────
init_db()
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

st.set_page_config(
    page_title="CivicReport Pro",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  #MainMenu, footer, header {visibility: hidden;}

  /* Cards */
  .metric-card {
    background: linear-gradient(135deg, #1e293b, #0f172a);
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 20px 24px;
    text-align: center;
    margin-bottom: 8px;
  }
  .metric-card .val { font-size: 36px; font-weight: 900; color: #60a5fa; }
  .metric-card .lbl { font-size: 13px; color: #94a3b8; margin-top: 4px; }

  /* Badges */
  .badge { display:inline-block; padding:3px 12px; border-radius:20px; font-size:12px; font-weight:700; }
  .badge-pending    { background:#fef9c3; color:#78350f; }
  .badge-progress   { background:#dbeafe; color:#1e3a8a; }
  .badge-resolved   { background:#d1fae5; color:#064e3b; }

  /* Section title */
  .page-title {
    font-size: 28px; font-weight: 900; color: #f1f5f9;
    border-left: 4px solid #2563eb;
    padding-left: 14px; margin-bottom: 6px;
  }
  .page-sub { font-size: 14px; color: #64748b; margin-bottom: 24px; padding-left: 18px; }

  /* Hero banner */
  .hero {
    background: linear-gradient(135deg, #1d4ed8 0%, #0f172a 100%);
    border-radius: 16px;
    padding: 40px 36px;
    margin-bottom: 28px;
    color: white;
  }
  .hero h1 { font-size: 32px; font-weight: 900; margin: 0 0 8px; }
  .hero p  { font-size: 16px; color: #bfdbfe; margin: 0; }

  /* Complaint card */
  .complaint-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 12px;
  }
  .complaint-card h4 { color: #60a5fa; margin: 0 0 6px; }
  .complaint-card p  { color: #94a3b8; font-size: 13px; margin: 2px 0; }

  /* Success box */
  .success-box {
    background: linear-gradient(135deg, #064e3b, #065f46);
    border: 1px solid #10b981;
    border-radius: 14px;
    padding: 32px;
    text-align: center;
    color: white;
  }

  /* Sidebar branding */
  .sidebar-brand {
    background: linear-gradient(135deg, #1d4ed8, #1e40af);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    margin-bottom: 16px;
    color: white;
    font-size: 18px;
    font-weight: 800;
  }

  /* Star rating */
  .star { font-size: 24px; cursor: pointer; }

  /* Login card */
  .login-wrap {
    max-width: 440px;
    margin: 40px auto;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 40px 36px;
  }
  .login-wrap h2 { color: #f1f5f9; font-size: 24px; font-weight: 800; margin-bottom: 4px; }
  .login-wrap p  { color: #64748b; font-size: 14px; margin-bottom: 24px; }

  /* Tab override */
  div[data-testid="stTabs"] button { font-size: 15px; font-weight: 600; }

  [data-testid="stMetricValue"] { font-size: 32px !important; color: #60a5fa !important; }
</style>
""", unsafe_allow_html=True)

# ── Session defaults ───────────────────────────────────────────────────────────
for key, val in {"user": None, "page": "login", "submitted": None}.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ══════════════════════════════════════════════════════════════════════════════
# HELPER — Save uploaded image
# ══════════════════════════════════════════════════════════════════════════════
def save_image(uploaded):
    if not uploaded:
        return None
    fname = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{uploaded.name}"
    path  = os.path.join(UPLOAD_DIR, fname)
    with open(path, "wb") as f:
        f.write(uploaded.getbuffer())
    return fname


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: LOGIN / REGISTER
# ══════════════════════════════════════════════════════════════════════════════
def page_login():
    # Centered hero
    st.markdown("""
    <div style="text-align:center; padding: 32px 0 16px;">
      <div style="font-size:56px">🏛️</div>
      <h1 style="color:#f1f5f9; font-size:32px; font-weight:900; margin:8px 0 4px;">CivicReport Pro</h1>
      <p style="color:#64748b; font-size:15px;">Report civic issues · Track progress · Make your city better</p>
    </div>
    """, unsafe_allow_html=True)

    col = st.columns([1, 1.6, 1])[1]   # center column

    with col:
        tab_login, tab_reg = st.tabs(["🔐 Login", "📝 Register"])

        # ── LOGIN ──────────────────────────────────────────────────────────
        with tab_login:
            st.markdown("<br>", unsafe_allow_html=True)
            email    = st.text_input("📧 Email", placeholder="Enter your email", key="li_email")
            password = st.text_input("🔑 Password", type="password", placeholder="Enter password", key="li_pw")
            st.markdown("<br>", unsafe_allow_html=True)

            if st.button("Login →", use_container_width=True, type="primary"):
                if not email or not password:
                    st.error("Please fill in all fields.")
                else:
                    user = login_user(email.strip(), password)
                    if user:
                        st.session_state.user = user
                        st.session_state.page = "admin_dash" if user["role"] == "admin" else "home"
                        st.rerun()
                    else:
                        st.error("❌ Invalid email or password.")

            st.markdown("<br>", unsafe_allow_html=True)
            st.info("🔑 **Admin login:** admin@civic.gov / Admin@123")

        # ── REGISTER ───────────────────────────────────────────────────────
        with tab_reg:
            st.markdown("<br>", unsafe_allow_html=True)
            r_name  = st.text_input("👤 Full Name", placeholder="Jane Smith", key="r_name")
            r_email = st.text_input("📧 Email",     placeholder="jane@email.com", key="r_email")
            r_pw    = st.text_input("🔑 Password",  type="password", placeholder="Min 6 characters", key="r_pw")
            r_pw2   = st.text_input("🔑 Confirm",   type="password", placeholder="Repeat password", key="r_pw2")
            st.markdown("<br>", unsafe_allow_html=True)

            if st.button("Create Account →", use_container_width=True, type="primary"):
                if not all([r_name, r_email, r_pw, r_pw2]):
                    st.error("Please fill all fields.")
                elif r_pw != r_pw2:
                    st.error("Passwords do not match.")
                elif len(r_pw) < 6:
                    st.error("Password must be at least 6 characters.")
                elif "@" not in r_email:
                    st.error("Enter a valid email address.")
                else:
                    ok, msg = register_user(r_name.strip(), r_email.strip(), r_pw)
                    if ok:
                        st.success("✅ Account created! Please login.")
                    else:
                        st.error(f"❌ {msg}")


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR (shown after login)
# ══════════════════════════════════════════════════════════════════════════════
def show_sidebar():
    u = st.session_state.user
    with st.sidebar:
        st.markdown(f'<div class="sidebar-brand">🏛️ CivicReport Pro</div>', unsafe_allow_html=True)
        st.markdown(f"👋 **{u['name']}**")
        st.caption(f"{'🛡️ Admin' if u['role']=='admin' else '👤 Citizen'} · {u['email']}")
        st.markdown("---")

        if u["role"] == "admin":
            pages = {
                "📊 Dashboard":       "admin_dash",
                "📋 All Complaints":  "all_complaints",
                "💬 Feedback":        "feedback_view",
            }
        else:
            pages = {
                "🏠 Home":            "home",
                "📤 Report Issue":    "report",
                "📁 My Complaints":   "my_complaints",
                "💬 Feedback":        "feedback",
            }

        for label, key in pages.items():
            active = "➡️ " if st.session_state.page == key else ""
            if st.button(f"{active}{label}", use_container_width=True, key=f"nav_{key}"):
                st.session_state.page = key
                st.session_state.submitted = None
                st.rerun()

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.page = "login"
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: HOME (citizen landing)
# ══════════════════════════════════════════════════════════════════════════════
def page_home():
    u = st.session_state.user
    st.markdown(f"""
    <div class="hero">
      <h1>Welcome back, {u['name']}! 👋</h1>
      <p>Use CivicReport Pro to report issues in your city and track their resolution.</p>
    </div>
    """, unsafe_allow_html=True)

    # Quick stats for this citizen
    my = get_complaints(user_id=u["id"])
    total_mine  = len(my)
    pending     = sum(1 for c in my if c["status"] == "Pending")
    resolved    = sum(1 for c in my if c["status"] == "Resolved")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="val">{total_mine}</div><div class="lbl">📋 My Reports</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="val">{pending}</div><div class="lbl">⏳ Pending</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="val">{resolved}</div><div class="lbl">✅ Resolved</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Quick action buttons
    st.markdown("### ⚡ Quick Actions")
    qa1, qa2, qa3 = st.columns(3)
    with qa1:
        if st.button("📤 Report New Issue", use_container_width=True, type="primary"):
            st.session_state.page = "report"; st.rerun()
    with qa2:
        if st.button("📁 View My Complaints", use_container_width=True):
            st.session_state.page = "my_complaints"; st.rerun()
    with qa3:
        if st.button("💬 Give Feedback", use_container_width=True):
            st.session_state.page = "feedback"; st.rerun()

    # Recent complaints
    if my:
        st.markdown("<br>### 🕐 Recent Reports")
        for c in my[:3]:
            badge = {"Pending":"badge-pending","In Progress":"badge-progress","Resolved":"badge-resolved"}.get(c["status"],"")
            st.markdown(f"""
            <div class="complaint-card">
              <h4>#{c['id']} — {c['issue_type']}</h4>
              <p>📍 {c['location']} &nbsp;|&nbsp; 🕐 {c['timestamp']}</p>
              <p>{c['description'][:100]}{'...' if len(c['description'])>100 else ''}</p>
              <span class="badge {badge}">{c['status']}</span>
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: REPORT ISSUE
# ══════════════════════════════════════════════════════════════════════════════
def page_report():
    st.markdown('<div class="page-title">📤 Report a Civic Issue</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Describe the issue and our AI will categorize it automatically.</div>', unsafe_allow_html=True)

    # Success screen
    if st.session_state.submitted:
        c = st.session_state.submitted
        st.markdown(f"""
        <div class="success-box">
          <div style="font-size:52px">✅</div>
          <h2 style="margin:12px 0 6px;">Complaint #{c['id']} Submitted!</h2>
          <p style="color:#6ee7b7">Category detected: <strong>{c['issue_type']}</strong></p>
          <p style="color:#a7f3d0; font-size:14px;">Our team will review your complaint shortly.</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📤 Report Another", use_container_width=True, type="primary"):
                st.session_state.submitted = None; st.rerun()
        with col2:
            if st.button("📁 My Complaints", use_container_width=True):
                st.session_state.page = "my_complaints"
                st.session_state.submitted = None; st.rerun()
        return

    u = st.session_state.user

    with st.form("report_form"):
        col1, col2 = st.columns(2)
        with col1:
            name  = st.text_input("👤 Full Name *", value=u["name"])
        with col2:
            email = st.text_input("📧 Email *", value=u["email"])

        location = st.text_input("📍 Location / Area *",
                                  placeholder="e.g. MG Road, near bus stop, Chennai")
        description = st.text_area("📋 Describe the Issue *",
                                    placeholder="Give as much detail as possible...",
                                    height=150)
        if description.strip():
            cat = categorize(description)
            st.info(f"🤖 **AI Category Detected:** {cat}")

        uploaded = st.file_uploader("📷 Upload Photo (optional)", type=["jpg","jpeg","png","webp"])
        if uploaded:
            st.image(uploaded, width=260, caption="Preview")

        submitted = st.form_submit_button("📤 Submit Complaint", use_container_width=True, type="primary")

    if submitted:
        errors = []
        if not name.strip():        errors.append("Name is required.")
        if not email.strip():       errors.append("Email is required.")
        if not location.strip():    errors.append("Location is required.")
        if not description.strip(): errors.append("Description is required.")

        if errors:
            for e in errors: st.error(f"⚠️ {e}")
        else:
            issue_type  = categorize(description)
            image_path  = save_image(uploaded)
            cid = insert_complaint(u["id"], name.strip(), email.strip(),
                                   issue_type, location.strip(),
                                   description.strip(), image_path)
            st.session_state.submitted = {"id": cid, "issue_type": issue_type}
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: MY COMPLAINTS (citizen)
# ══════════════════════════════════════════════════════════════════════════════
def page_my_complaints():
    st.markdown('<div class="page-title">📁 My Complaints</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Track the status of all your submitted reports.</div>', unsafe_allow_html=True)

    u = st.session_state.user
    complaints = get_complaints(user_id=u["id"])

    if not complaints:
        st.info("📭 You haven't submitted any complaints yet.")
        if st.button("📤 Report Your First Issue", type="primary"):
            st.session_state.page = "report"; st.rerun()
        return

    # Filter bar
    col1, col2 = st.columns([2, 2])
    with col1:
        sf = st.selectbox("Filter by Status", ["All","Pending","In Progress","Resolved"])
    with col2:
        tf = st.selectbox("Filter by Category", ["All","🕳️ Pothole","💡 Streetlight","🗑️ Garbage","💧 Water","🏗️ Road","🌳 Parks","📋 General"])

    filtered = [c for c in complaints
                if (sf == "All" or c["status"] == sf)
                and (tf == "All" or c["issue_type"] == tf)]

    st.markdown(f"**{len(filtered)} complaint(s) found**")
    st.markdown("---")

    for c in filtered:
        badge_cls = {"Pending":"badge-pending","In Progress":"badge-progress","Resolved":"badge-resolved"}.get(c["status"],"")
        with st.expander(f"#{c['id']} | {c['issue_type']} | {c['location']} | {c['status']}"):
            left, right = st.columns([2,1])
            with left:
                st.markdown(f"**📍 Location:** {c['location']}")
                st.markdown(f"**🤖 Category:** {c['issue_type']}")
                st.markdown(f"**🕐 Submitted:** {c['timestamp']}")
                st.markdown(f"**📋 Description:**")
                st.write(c["description"])
                st.markdown(f'<span class="badge {badge_cls}">{c["status"]}</span>', unsafe_allow_html=True)
            with right:
                if c["image_path"]:
                    img_path = os.path.join(UPLOAD_DIR, c["image_path"])
                    if os.path.exists(img_path):
                        st.image(Image.open(img_path), use_column_width=True)
                else:
                    st.caption("No image")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: FEEDBACK (citizen)
# ══════════════════════════════════════════════════════════════════════════════
def page_feedback():
    st.markdown('<div class="page-title">💬 Give Feedback</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Help us improve the CivicReport system.</div>', unsafe_allow_html=True)

    u = st.session_state.user

    with st.form("feedback_form"):
        st.markdown("#### ⭐ Rate your experience")
        rating = st.select_slider("Rating", options=[1,2,3,4,5],
                                   value=5,
                                   format_func=lambda x: "⭐" * x)
        message = st.text_area("💬 Your Feedback *",
                                placeholder="Tell us what you think about this platform...",
                                height=140)
        if st.form_submit_button("Submit Feedback →", use_container_width=True, type="primary"):
            if not message.strip():
                st.error("Please write your feedback.")
            else:
                insert_feedback(u["id"], rating, message.strip())
                st.success("✅ Thank you for your feedback!")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ADMIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
def page_admin_dash():
    st.markdown('<div class="page-title">📊 Admin Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Overview of all civic complaints and system activity.</div>', unsafe_allow_html=True)

    stats = get_stats()

    # ── Metric row ────────────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    cards = [
        (c1, stats["total"],    "📋 Total Reports"),
        (c2, stats["pending"],  "⏳ Pending"),
        (c3, stats["progress"], "🔄 In Progress"),
        (c4, stats["resolved"], "✅ Resolved"),
        (c5, stats["users"],    "👥 Citizens"),
    ]
    for col, val, lbl in cards:
        with col:
            st.markdown(f'<div class="metric-card"><div class="val">{val}</div><div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    ch1, ch2 = st.columns(2)

    with ch1:
        st.markdown("#### 🥧 Issues by Category")
        if stats["by_cat"]:
            df_cat = pd.DataFrame(list(stats["by_cat"].items()), columns=["Category","Count"])
            fig = px.pie(df_cat, names="Category", values="Count",
                         color_discrete_sequence=px.colors.sequential.Blues_r,
                         hole=0.4)
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               font_color="#f1f5f9", legend_font_color="#f1f5f9", margin=dict(t=20,b=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data yet.")

    with ch2:
        st.markdown("#### 📊 Status Breakdown")
        status_data = {"Pending": stats["pending"], "In Progress": stats["progress"], "Resolved": stats["resolved"]}
        df_status = pd.DataFrame(list(status_data.items()), columns=["Status","Count"])
        fig2 = px.bar(df_status, x="Status", y="Count",
                      color="Status",
                      color_discrete_map={"Pending":"#fbbf24","In Progress":"#60a5fa","Resolved":"#34d399"})
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font_color="#f1f5f9", showlegend=False, margin=dict(t=20,b=20))
        st.plotly_chart(fig2, use_container_width=True)

    # ── Daily trend ────────────────────────────────────────────────────────────
    if stats["by_day"]:
        st.markdown("#### 📈 Complaints This Week")
        df_day = pd.DataFrame(list(stats["by_day"].items()), columns=["Date","Count"])
        fig3 = px.line(df_day, x="Date", y="Count", markers=True,
                       line_shape="spline", color_discrete_sequence=["#60a5fa"])
        fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font_color="#f1f5f9", margin=dict(t=20,b=20))
        st.plotly_chart(fig3, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ALL COMPLAINTS (admin)
# ══════════════════════════════════════════════════════════════════════════════
def page_all_complaints():
    st.markdown('<div class="page-title">📋 All Complaints</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Review and update status of all submitted complaints.</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2,2,1])
    with col1:
        sf = st.selectbox("Status", ["All","Pending","In Progress","Resolved"])
    with col2:
        tf = st.selectbox("Category", ["All","🕳️ Pothole","💡 Streetlight","🗑️ Garbage","💧 Water","🏗️ Road","🌳 Parks","📋 General"])
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Refresh", use_container_width=True): st.rerun()

    complaints = get_complaints(
        status=None if sf=="All" else sf,
        issue_type=None if tf=="All" else tf
    )

    st.markdown(f"**{len(complaints)} complaint(s)**")
    st.markdown("---")

    if not complaints:
        st.info("📭 No complaints found.")
        return

    for c in complaints:
        badge_cls = {"Pending":"badge-pending","In Progress":"badge-progress","Resolved":"badge-resolved"}.get(c["status"],"")
        with st.expander(f"#{c['id']} | {c['issue_type']} | {c['name']} | {c['location']} | {c['status']}"):
            left, right = st.columns([2,1])
            with left:
                st.markdown(f"**👤 Name:** {c['name']}")
                st.markdown(f"**📧 Email:** {c['email']}")
                st.markdown(f"**📍 Location:** {c['location']}")
                st.markdown(f"**🤖 Category:** {c['issue_type']}")
                st.markdown(f"**🕐 Submitted:** {c['timestamp']}")
                st.markdown("**📋 Description:**")
                st.write(c["description"])
                st.markdown(f'<span class="badge {badge_cls}">{c["status"]}</span>', unsafe_allow_html=True)
            with right:
                if c["image_path"]:
                    img_path = os.path.join(UPLOAD_DIR, c["image_path"])
                    if os.path.exists(img_path):
                        st.image(Image.open(img_path), use_column_width=True)
                else:
                    st.caption("No image")

                st.markdown("**Update Status:**")
                ns = st.selectbox("", ["Pending","In Progress","Resolved"],
                                   index=["Pending","In Progress","Resolved"].index(c["status"]),
                                   key=f"sel_{c['id']}", label_visibility="collapsed")
                if st.button("💾 Save", key=f"sv_{c['id']}", use_container_width=True):
                    update_status(c["id"], ns)
                    st.success(f"Updated to {ns}")
                    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: FEEDBACK VIEW (admin)
# ══════════════════════════════════════════════════════════════════════════════
def page_feedback_view():
    st.markdown('<div class="page-title">💬 Citizen Feedback</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">All feedback submitted by citizens.</div>', unsafe_allow_html=True)

    feedbacks = get_feedback()
    if not feedbacks:
        st.info("No feedback submitted yet.")
        return

    avg = sum(f["rating"] for f in feedbacks) / len(feedbacks)
    col1, col2 = st.columns(2)
    col1.metric("⭐ Average Rating", f"{avg:.1f} / 5")
    col2.metric("💬 Total Responses", len(feedbacks))
    st.markdown("---")

    for f in feedbacks:
        stars = "⭐" * f["rating"]
        st.markdown(f"""
        <div class="complaint-card">
          <h4>{stars} — {f['name']}</h4>
          <p>{f['message']}</p>
          <p style="font-size:11px; color:#475569;">{f['timestamp']}</p>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.user:
    page_login()
else:
    show_sidebar()
    p = st.session_state.page
    if   p == "home":            page_home()
    elif p == "report":          page_report()
    elif p == "my_complaints":   page_my_complaints()
    elif p == "feedback":        page_feedback()
    elif p == "admin_dash":      page_admin_dash()
    elif p == "all_complaints":  page_all_complaints()
    elif p == "feedback_view":   page_feedback_view()
