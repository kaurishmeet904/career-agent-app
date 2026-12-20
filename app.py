from html import escape as esc
import re
import sqlite3

import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="AI Personal Career Agent",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
MODEL = "gemini-3.5-flash-lite"
SYSTEM = (
    "Always reply in simple English only, even if the user writes in Hindi or Hinglish. "
    "Never use Hindi or Hinglish words."
)
STATUSES = ["Applied", "Interview", "Offer", "Rejected"]
STATUS_STYLE = {
    "Applied": ("#dbeafe", "#1d4ed8"),
    "Interview": ("#fef3c7", "#b45309"),
    "Offer": ("#dcfce7", "#15803d"),
    "Rejected": ("#fee2e2", "#b91c1c"),
}
STATUS_BAR = {
    "Applied": "linear-gradient(90deg,#60a5fa,#3b82f6)",
    "Interview": "linear-gradient(90deg,#fbbf24,#f59e0b)",
    "Offer": "linear-gradient(90deg,#4ade80,#16a34a)",
    "Rejected": "linear-gradient(90deg,#f87171,#dc2626)",
}
BRAND_GRAD = "linear-gradient(90deg,#4f46e5,#7c3aed)"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button, .stApp li,
.stApp h1, .stApp h2, .stApp h3, .hero, .kpi, .sec, .sub, .tbl, .paper, .qcard, .brand {font-family: 'Inter', system-ui, sans-serif;}
.stApp {background: #f6f7fb;}
.block-container {padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1200px;}
#MainMenu, footer, .stDeployButton {display: none !important;}
header[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"] {background: linear-gradient(180deg,#1e1b4b 0%,#312e81 100%);}
[data-testid="stSidebar"] * {color: #e0e7ff;}
[data-testid="stSidebar"] .stButton > button {background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.3); box-shadow: none;}
.brand {display: flex; align-items: center; gap: 12px; margin-bottom: 18px;}
.logo {width: 44px; height: 44px; border-radius: 14px; background: linear-gradient(135deg,#818cf8,#ec4899); display: flex; align-items: center; justify-content: center; font-size: 22px;}
.bt {font-size: 19px; font-weight: 800; color: #ffffff !important;}
.bs {font-size: 12px; opacity: .75;}
.side-h {font-size: 11px; font-weight: 700; letter-spacing: 1.2px; text-transform: uppercase; opacity: .6; margin: 22px 0 8px;}
.side-item {font-size: 14px; padding: 6px 0; opacity: .92;}
.side-chip {display: inline-block; font-size: 12px; padding: 3px 10px; border-radius: 999px; background: rgba(255,255,255,.12); margin: 0 6px 6px 0;}
.side-foot {margin-top: 26px; font-size: 12px; opacity: .7; line-height: 1.6; border-top: 1px solid rgba(255,255,255,.15); padding-top: 12px;}
.hero {background: linear-gradient(120deg,#4f46e5,#7c3aed 60%,#ec4899); border-radius: 22px; padding: 30px 34px; color: #fff; box-shadow: 0 14px 34px rgba(79,70,229,.30); margin-bottom: 22px; position: relative; overflow: hidden;}
.hero:after {content: ""; position: absolute; right: -60px; top: -70px; width: 250px; height: 250px; background: rgba(255,255,255,.12); border-radius: 50%;}
.ht {font-size: 34px; font-weight: 800; letter-spacing: -.5px; color: #fff;}
.hp {margin: 6px 0 16px; font-size: 17px; color: rgba(255,255,255,.92);}
.chip {display: inline-block; background: rgba(255,255,255,.18); border: 1px solid rgba(255,255,255,.35); padding: 4px 13px; border-radius: 999px; font-size: 13px; font-weight: 500; margin: 0 8px 6px 0; color: #fff;}
.stTabs [data-baseweb="tab-list"] {gap: 6px; background: #ffffff; padding: 6px; border-radius: 16px; border: 1px solid #eceef5; box-shadow: 0 2px 12px rgba(15,23,42,.05); margin-bottom: 14px;}
.stTabs [data-baseweb="tab"] {height: 44px; border-radius: 12px; padding: 0 18px; font-weight: 600; background: transparent;}
.stTabs [data-baseweb="tab"] p {font-weight: 600; font-size: 15px; color: #475569;}
.stTabs [aria-selected="true"] {background: linear-gradient(90deg,#4f46e5,#7c3aed);}
.stTabs [aria-selected="true"] p {color: #ffffff !important;}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {display: none;}
[class*="st-key-card_"] {background: #ffffff; border: 1px solid #eceef5; border-radius: 18px; padding: 20px 22px; box-shadow: 0 2px 12px rgba(15,23,42,.05);}
.kpi {background: #fff; border: 1px solid #eceef5; border-radius: 18px; padding: 16px 18px; display: flex; align-items: center; gap: 14px; box-shadow: 0 2px 12px rgba(15,23,42,.05); transition: transform .2s, box-shadow .2s;}
.kpi:hover {transform: translateY(-3px); box-shadow: 0 12px 26px rgba(15,23,42,.10);}
.ic {width: 46px; height: 46px; border-radius: 14px; display: flex; align-items: center; justify-content: center; font-size: 22px; flex-shrink: 0;}
.kv {font-size: 26px; font-weight: 800; line-height: 1.1; color: #0f172a;}
.kl {font-size: 13px; color: #64748b; font-weight: 500;}
.sec {font-size: 18px; font-weight: 700; color: #0f172a; margin: 0 0 2px;}
.sub {font-size: 13px; color: #64748b; margin: 0 0 14px;}
.bar-row {margin-bottom: 12px;}
.bar-top {display: flex; justify-content: space-between; font-size: 13.5px; font-weight: 600; color: #334155; margin-bottom: 5px;}
.bar {height: 9px; background: #eef0f6; border-radius: 99px; overflow: hidden;}
.bar-fill {height: 100%; border-radius: 99px;}
.ring {width: 132px; height: 132px; border-radius: 50%; background: conic-gradient(#4f46e5 calc(var(--p) * 1%), #e5e7eb 0); display: flex; align-items: center; justify-content: center; margin: 4px auto 12px;}
.ring-in {width: 100px; height: 100px; border-radius: 50%; background: #fff; display: flex; flex-direction: column; align-items: center; justify-content: center;}
.ring-in b {font-size: 26px; color: #0f172a;}
.ring-in span {font-size: 12px; color: #64748b;}
.pill {display: inline-block; font-size: 12px; padding: 3px 10px; border-radius: 999px; background: #eef2ff; color: #4338ca; margin: 0 6px 6px 0; font-weight: 600;}
.empty {text-align: center; padding: 26px 10px; color: #64748b; font-size: 14px;}
.empty .ei {font-size: 34px; margin-bottom: 6px;}
.empty small {display: block; margin-top: 4px; color: #94a3b8;}
.tbl {width: 100%; border-collapse: collapse; font-size: 14px;}
.tbl th {text-align: left; font-size: 12px; text-transform: uppercase; letter-spacing: .8px; color: #64748b; padding: 8px 10px; border-bottom: 1px solid #e5e7eb;}
.tbl td {padding: 11px 10px; border-bottom: 1px solid #f1f5f9; color: #0f172a;}
.tbl tr:last-child td {border-bottom: none;}
.badge {display: inline-block; padding: 3px 12px; border-radius: 999px; font-size: 12px; font-weight: 700;}
.task {padding: 6px 0; font-size: 14px; color: #0f172a;}
.task.done {color: #94a3b8; text-decoration: line-through;}
.paper {background: #fff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 24px 28px; font-size: 13.5px; line-height: 1.65; max-height: 520px; overflow: auto; color: #111827;}
.qcard {background: linear-gradient(135deg,#eef2ff,#fdf2f8); border: 1px solid #e0e7ff; border-radius: 16px; padding: 20px 24px; margin: 6px 0 14px;}
.qtag {font-size: 12px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; color: #6366f1; margin-bottom: 6px;}
.qtext {font-size: 19px; font-weight: 600; color: #1e1b4b; line-height: 1.45;}
.scorebox {display: inline-flex; align-items: baseline; gap: 6px; border: 3px solid; border-radius: 18px; padding: 8px 22px; margin-bottom: 10px;}
.scorebox span {font-size: 38px; font-weight: 800;}
.scorebox small {font-size: 15px; color: #64748b;}
.stButton > button, .stDownloadButton > button {background: linear-gradient(90deg,#4f46e5,#7c3aed); color: #fff; border: 0; border-radius: 12px; padding: .55rem 1.2rem; font-weight: 600; box-shadow: 0 4px 12px rgba(79,70,229,.28); transition: transform .15s, box-shadow .15s;}
.stButton > button:hover, .stDownloadButton > button:hover {transform: translateY(-2px); box-shadow: 0 8px 18px rgba(79,70,229,.38); color: #fff;}
.stButton > button p, .stDownloadButton > button p {color: #fff;}
[data-testid="stWidgetLabel"] p {font-weight: 600; color: #334155;}
.stTextInput input, .stTextArea textarea {border-radius: 12px;}
div[data-baseweb="select"] > div {border-radius: 12px;}
[data-testid="stChatMessage"] {background: #fff; border: 1px solid #eceef5; border-radius: 16px; padding: 14px 16px; box-shadow: 0 2px 8px rgba(15,23,42,.04); margin-bottom: 10px;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------- Helpers ----------------
def ask(prompt, spinner="Thinking..."):
    with st.spinner(spinner):
        try:
            r = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(system_instruction=SYSTEM),
            )
            return r.text or "No response received. Please try again."
        except Exception as e:
            return f"Error: {e}"


def transcribe(audio_bytes):
    with st.spinner("Listening..."):
        try:
            r = client.models.generate_content(
                model=MODEL,
                contents=[
                    "Transcribe this audio exactly. Output only the spoken text.",
                    types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                ],
            )
            return (r.text or "").strip()
        except Exception as e:
            return f"Error: {e}"


def speak(text):
    try:
        import io
        from gtts import gTTS

        fp = io.BytesIO()
        gTTS(text=text, lang="en").write_to_fp(fp)
        return fp.getvalue()
    except Exception:
        return None


def badge(status):
    bg, fg = STATUS_STYLE.get(status, ("#e2e8f0", "#334155"))
    return f'<span class="badge" style="background:{bg};color:{fg}">{esc(str(status))}</span>'


def kpi(icon, value, label, bg):
    return (
        f'<div class="kpi"><div class="ic" style="background:{bg}">{icon}</div>'
        f'<div><div class="kv">{value}</div><div class="kl">{label}</div></div></div>'
    )


def bar(label, pct, color=BRAND_GRAD, right=None):
    right = f"{pct}%" if right is None else right
    return (
        f'<div class="bar-row"><div class="bar-top"><span>{esc(str(label))}</span><span>{right}</span></div>'
        f'<div class="bar"><div class="bar-fill" style="width:{pct}%;background:{color}"></div></div></div>'
    )


def sec(title, sub=""):
    out = f'<div class="sec">{title}</div>'
    if sub:
        out += f'<div class="sub">{sub}</div>'
    st.markdown(out, unsafe_allow_html=True)


def empty(icon, text, hint=""):
    st.markdown(
        f'<div class="empty"><div class="ei">{icon}</div><div>{text}</div><small>{hint}</small></div>',
        unsafe_allow_html=True,
    )


def card(key):
    return st.container(key=f"card_{key}")


def jobs_table(df):
    rows = "".join(
        f"<tr><td>{r.id}</td><td><b>{esc(str(r.company))}</b></td>"
        f"<td>{esc(str(r.role))}</td><td>{badge(r.status)}</td></tr>"
        for r in df.itertuples()
    )
    return (
        '<table class="tbl"><thead><tr><th>#</th><th>Company</th><th>Role</th><th>Status</th></tr></thead>'
        f"<tbody>{rows}</tbody></table>"
    )


# ---------------- Database ----------------
if "db_conn" not in st.session_state:
    st.session_state.db_conn = sqlite3.connect(":memory:", check_same_thread=False)
conn = st.session_state.db_conn
conn.executescript(
    """
CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY AUTOINCREMENT, company TEXT, role TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS skills(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, level INTEGER);
CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, done INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS interviews(id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT, score REAL);
"""
)
conn.commit()


def q(sql, params=()):
    return pd.read_sql(sql, conn, params=params)


def run(sql, params=()):
    conn.execute(sql, params)
    conn.commit()


def load_demo():
    loaded = False
    if q("SELECT COUNT(*) AS c FROM jobs")["c"].iloc[0] == 0:
        conn.executemany(
            "INSERT INTO jobs(company, role, status) VALUES(?,?,?)",
            [
                ("TCS", "Python Developer", "Applied"),
                ("Infosys", "Data Analyst", "Interview"),
                ("Wipro", "Backend Developer", "Offer"),
                ("Accenture", "QA Engineer", "Rejected"),
                ("Zoho", "Software Engineer", "Applied"),
            ],
        )
        loaded = True
    if q("SELECT COUNT(*) AS c FROM skills")["c"].iloc[0] == 0:
        conn.executemany(
            "INSERT INTO skills(name, level) VALUES(?,?)",
            [("Python", 80), ("SQL", 65), ("HTML / CSS", 70), ("Streamlit", 60)],
        )
        loaded = True
    if q("SELECT COUNT(*) AS c FROM tasks")["c"].iloc[0] == 0:
        conn.executemany(
            "INSERT INTO tasks(title, done) VALUES(?,?)",
            [
                ("Update my resume", 1),
                ("Practice 5 mock interviews", 0),
                ("Apply to 3 companies", 1),
                ("Learn Git and GitHub", 0),
            ],
        )
        loaded = True
    if q("SELECT COUNT(*) AS c FROM interviews")["c"].iloc[0] == 0:
        conn.executemany(
            "INSERT INTO interviews(role, score) VALUES(?,?)",
            [("Python Developer", 6.5), ("Python Developer", 7.5), ("Data Analyst", 8.5)],
        )
        loaded = True
    conn.commit()
    return loaded


# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="logo">🎯</div><div><div class="bt">CareerAgent</div>'
        '<div class="bs">AI Personal Career Agent</div></div></div>'
        '<div class="side-h">Features</div>'
        '<div class="side-item">💬 AI career chat</div>'
        '<div class="side-item">📄 Resume builder + ATS score</div>'
        '<div class="side-item">🎤 Mock interview with voice</div>'
        '<div class="side-item">📋 Application tracker</div>'
        '<div class="side-item">🧠 Skills and tasks</div>'
        '<div class="side-item">📊 Progress dashboard</div>'
        '<div class="side-h">Demo</div>',
        unsafe_allow_html=True,
    )
    if st.button("✨ Load sample data", use_container_width=True):
        if load_demo():
            st.toast("Sample data loaded!", icon="✅")
        else:
            st.toast("Sample data only loads into empty sections.", icon="ℹ️")
    st.markdown(
        '<div class="side-h">Built with</div>'
        '<span class="side-chip">Python</span><span class="side-chip">Streamlit</span>'
        '<span class="side-chip">Gemini API</span><span class="side-chip">SQLite</span>'
        '<span class="side-chip">gTTS</span>'
        '<div class="side-foot">Minor Project · MCA 3rd Year<br>Ishmeet Kaur · RKGIT</div>',
        unsafe_allow_html=True,
    )

# ---------------- Hero ----------------
st.markdown(
    '<div class="hero"><div class="ht">🎯 AI Personal Career Agent</div>'
    '<div class="hp">Your all-in-one career companion</div>'
    '<span class="chip">💬 AI Chat</span><span class="chip">📄 Resume Builder</span>'
    '<span class="chip">🎤 Mock Interview</span><span class="chip">📋 Job Tracker</span>'
    '<span class="chip">📊 Analytics</span></div>',
    unsafe_allow_html=True,
)

tab0, tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📊 Dashboard",
        "💬 AI Chat",
        "📄 Resume Builder",
        "🎤 Mock Interview",
        "📋 Application Tracker",
        "🧠 Skills & Tasks",
    ]
)

# ================= Dashboard =================
with tab0:
    jobs = q("SELECT * FROM jobs")
    skills = q("SELECT * FROM skills")
    tasks = q("SELECT * FROM tasks")
    iv = q("SELECT * FROM interviews")

    ss = st.session_state
    resume_fields = {
        "r_name": "Resume: name",
        "r_email": "Resume: email",
        "r_phone": "Resume: phone",
        "r_edu": "Resume: education",
        "r_skills": "Resume: skills",
        "r_proj": "Resume: projects",
    }
    checks = [(label, bool(str(ss.get(k, "")).strip())) for k, label in resume_fields.items()]
    checks += [
        ("Add a skill", not skills.empty),
        ("Track an application", not jobs.empty),
        ("Add a task", not tasks.empty),
        ("Take a mock interview", not iv.empty),
    ]
    completion = int(sum(ok for _, ok in checks) / len(checks) * 100)
    missing = [label for label, ok in checks if not ok]

    avg_score = f"{iv['score'].mean():.1f}" if not iv.empty else "–"
    n_interviews = int((jobs["status"] == "Interview").sum()) if not jobs.empty else 0
    n_offers = int((jobs["status"] == "Offer").sum()) if not jobs.empty else 0

    k = st.columns(5)
    k[0].markdown(kpi("📨", len(jobs), "Applications", "#e0e7ff"), unsafe_allow_html=True)
    k[1].markdown(kpi("🤝", n_interviews, "Interviews", "#fef3c7"), unsafe_allow_html=True)
    k[2].markdown(kpi("🏆", n_offers, "Offers", "#dcfce7"), unsafe_allow_html=True)
    k[3].markdown(kpi("⭐", avg_score, "Avg mock score", "#fce7f3"), unsafe_allow_html=True)
    k[4].markdown(kpi("✅", f"{completion}%", "Profile complete", "#cffafe"), unsafe_allow_html=True)
    st.write("")

    left, right = st.columns([3, 2])
    with left:
        with card("pipeline"):
            sec("Application pipeline", "Where your job applications stand")
            if jobs.empty:
                empty("📭", "No applications yet.", "Add one in the Application Tracker tab.")
            else:
                total = len(jobs)
                counts = jobs["status"].value_counts()
                bars = "".join(
                    bar(s, int(counts.get(s, 0) / total * 100), STATUS_BAR[s], right=str(int(counts.get(s, 0))))
                    for s in STATUSES
                )
                st.markdown(bars, unsafe_allow_html=True)
                st.markdown(
                    '<div class="sub" style="margin-top:16px">Recent applications</div>'
                    + jobs_table(jobs.tail(5).iloc[::-1]),
                    unsafe_allow_html=True,
                )
    with right:
        with card("profile"):
            sec("Profile strength")
            st.markdown(
                f'<div class="ring" style="--p:{completion}"><div class="ring-in">'
                f"<b>{completion}%</b><span>complete</span></div></div>",
                unsafe_allow_html=True,
            )
            if missing:
                st.markdown(
                    '<div class="sub">Still to do:</div>'
                    + "".join(f'<span class="pill">{esc(m)}</span>' for m in missing[:5]),
                    unsafe_allow_html=True,
                )
            else:
                st.markdown('<div class="sub">🎉 Your profile is complete!</div>', unsafe_allow_html=True)
        st.write("")
        with card("skills_dash"):
            sec("Skill development")
            if skills.empty:
                empty("🧠", "No skills added yet.", "Add them in the Skills & Tasks tab.")
            else:
                st.markdown(
                    "".join(bar(r.name, int(r.level)) for r in skills.itertuples()),
                    unsafe_allow_html=True,
                )

    st.write("")
    b1, b2 = st.columns(2)
    with b1:
        with card("tasks_dash"):
            sec("Career tasks")
            if tasks.empty:
                empty("📝", "No tasks yet.", "Add some in the Skills & Tasks tab.")
            else:
                d = int(tasks["done"].sum())
                st.markdown(
                    bar(f"{d} of {len(tasks)} tasks done", int(d / len(tasks) * 100))
                    + "".join(
                        f'<div class="task{" done" if r.done else ""}">{"✅" if r.done else "⬜"} {esc(str(r.title))}</div>'
                        for r in tasks.itertuples()
                    ),
                    unsafe_allow_html=True,
                )
    with b2:
        with card("scores_dash"):
            sec("Mock interview scores", "Your score for each practice round (out of 10)")
            if iv.empty:
                empty("🎤", "No mock interviews yet.", "Take one in the Mock Interview tab.")
            else:
                st.line_chart(iv["score"], color="#7c3aed", height=220)

# ================= AI Chat =================
with tab1:


    def respond(text):
        st.session_state.messages.append({"role": "user", "content": text})
        history = "\n".join(f'{m["role"]}: {m["content"]}' for m in st.session_state.messages)
        reply = ask(
            "You are a friendly career guidance assistant. Give short, practical advice.\n" + history,
            "Thinking...",
        )
        st.session_state.messages.append({"role": "assistant", "content": reply})


    def set_pending(text):
        st.session_state.pending = text


    if "messages" not in st.session_state:
        st.session_state.messages = []

    sec("Career assistant", "Ask for career advice, learning plans, resume tips and more")

    pending = st.session_state.pop("pending", None)
    if pending:
        respond(pending)

    if not st.session_state.messages:
        st.markdown('<div class="sub">Try one of these to get started:</div>', unsafe_allow_html=True)
        starters = [
            "How do I become a Python developer?",
            "Which skills are in demand in 2026?",
            "Give me a 30-day interview preparation plan",
        ]
        cols = st.columns(3)
        for i, text in enumerate(starters):
            cols[i].button(text, key=f"starter_{i}", use_container_width=True, on_click=set_pending, args=(text,))

    for m in st.session_state.messages:
        with st.chat_message(m["role"], avatar="🎯" if m["role"] == "assistant" else "🧑‍💻"):
            st.write(m["content"])

    msg = st.chat_input("Ask me anything about your career...")
    if msg:
        respond(msg)
        st.rerun()

    if st.session_state.messages:
        if st.button("🗑️ Clear chat", key="clear_chat"):
            st.session_state.messages = []
            st.rerun()

# ================= Resume Builder =================
with tab2:
    left, right = st.columns(2)
    with left:
        with card("resume_form"):
            sec("Your details", "Fill this in and let AI write your resume")
            a, b = st.columns(2)
            name = a.text_input("Full Name", key="r_name")
            email = b.text_input("Email", key="r_email")
            phone = a.text_input("Phone", key="r_phone")
            target = b.text_input("Target Job Role", "Python Developer", key="r_target")
            template = st.selectbox("Template", ["Modern", "Classic", "ATS-Friendly"], key="r_template")
            edu = st.text_area("Education", key="r_edu", height=90)
            skills_txt = st.text_area("Skills (separated by commas)", key="r_skills", height=90)
            proj = st.text_area("Projects / Experience", key="r_proj", height=110)
            if st.button("✨ Generate Resume with AI"):
                if not name or not skills_txt:
                    st.warning("Please fill in at least Name and Skills.")
                else:
                    style = {
                        "Modern": "modern with a short punchy summary and clear section headings",
                        "Classic": "traditional and formal",
                        "ATS-Friendly": "very simple plain text with standard headings and keywords for ATS",
                    }[template]
                    st.session_state.resume = ask(
                        f"Create a one-page resume in plain text for a fresher, style: {style}.\n"
                        f"Name: {name}\nEmail: {email}\nPhone: {phone}\nTarget role: {target}\n"
                        f"Education: {edu}\nSkills: {skills_txt}\nProjects/Experience: {proj}\n"
                        "Sections: Summary, Education, Skills, Projects. "
                        "Do not invent facts that are not given. Use strong action words. Write in English. "
                        "Do not use markdown symbols like ** or #.",
                        "Writing your resume...",
                    )
    with right:
        with card("resume_prev"):
            sec("Resume preview", "Your generated resume appears here")
            if "resume" in st.session_state:
                st.markdown(
                    '<div class="paper">' + esc(st.session_state.resume).replace("\n", "<br>") + "</div>",
                    unsafe_allow_html=True,
                )
                st.write("")
                st.download_button("⬇️ Download Resume (.txt)", st.session_state.resume, file_name="resume.txt")
            else:
                empty("📄", "No resume yet.", "Fill in your details and click Generate.")

    if "resume" in st.session_state:
        st.write("")
        with card("resume_opt"):
            sec("Resume optimizer", "Get an ATS match score and improvement tips")
            jd = st.text_area("Paste a job description (optional)", key="r_jd", height=110)
            if st.button("🚀 Optimize Resume"):
                st.session_state.opt = ask(
                    f"Resume:\n{st.session_state.resume}\n\n"
                    f"Job description:\n{jd or 'General ' + target + ' role'}\n\n"
                    "Give: 1) ATS match score out of 100, 2) missing keywords, 3) 4 specific improvements. "
                    "Keep it short and write in English.",
                    "Analyzing your resume...",
                )
            if "opt" in st.session_state:
                st.markdown(st.session_state.opt)

# ================= Mock Interview =================
with tab3:
    with card("iv_setup"):
        sec("Mock interview", "Practice with AI-generated questions and get instant feedback")
        a, b = st.columns([2, 1])
        role = a.text_input("Which job role is the interview for?", "Python Developer", key="iv_role")
        level = b.selectbox("Difficulty", ["Easy", "Medium", "Hard"], key="iv_level")
        if st.button("🎲 Generate New Question"):
            qn = ask(
                f"Ask ONE {level} interview question for a {role} fresher. Only the question, in English.",
                "Preparing your question...",
            )
            st.session_state.question = qn
            st.session_state.q_level = level
            st.session_state.q_audio = speak(qn)
            st.session_state.voice_text = ""
            st.session_state.iv_ans = ""
            st.session_state.pop("feedback_text", None)
            st.session_state.pop("score", None)

    if "question" in st.session_state:
        st.write("")
        with card("iv_answer"):
            st.markdown(
                f'<div class="qcard"><div class="qtag">Question · {esc(st.session_state.get("q_level", ""))}</div>'
                f'<div class="qtext">{esc(st.session_state.question)}</div></div>',
                unsafe_allow_html=True,
            )
            if st.session_state.get("q_audio"):
                st.audio(st.session_state.q_audio, format="audio/mp3")

            typed = st.text_area("Type your answer", key="iv_ans", height=130)
            st.markdown('<div class="sub">Or answer with your voice:</div>', unsafe_allow_html=True)
            audio = st.audio_input("Click the mic and speak", key="iv_audio")
            if audio is not None and st.button("Convert Voice to Text"):
                st.session_state.voice_text = transcribe(audio.getvalue())
            if st.session_state.get("voice_text"):
                st.success("You said: " + st.session_state.voice_text)

            answer = typed.strip() or st.session_state.get("voice_text", "")
            if st.button("📝 Get Feedback"):
                if not answer:
                    st.warning("Please type your answer or speak it first.")
                else:
                    fb = ask(
                        f"Question: {st.session_state.question}\nAnswer: {answer}\n"
                        "First line must be exactly 'SCORE: X/10'. Then give 2 strengths, "
                        "2 improvements and a better sample answer. Keep it short. Write in English.",
                        "Evaluating your answer...",
                    )
                    m = re.search(r"SCORE:\s*(\d+(?:\.\d+)?)", fb)
                    if m:
                        st.session_state.score = float(m.group(1))
                        run("INSERT INTO interviews(role, score) VALUES(?,?)", (role, float(m.group(1))))
                    else:
                        st.session_state.pop("score", None)
                    st.session_state.feedback_text = re.sub(r"^\s*SCORE:[^\n]*\n?", "", fb, count=1)

    if "feedback_text" in st.session_state:
        st.write("")
        with card("iv_feedback"):
            sec("Your feedback")
            sc = st.session_state.get("score")
            if sc is not None:
                col = "#16a34a" if sc >= 7 else ("#d97706" if sc >= 5 else "#dc2626")
                st.markdown(
                    f'<div class="scorebox" style="border-color:{col}"><span style="color:{col}">{sc:g}</span>'
                    "<small>/ 10</small></div>",
                    unsafe_allow_html=True,
                )
            st.markdown(st.session_state.feedback_text)

# ================= Application Tracker =================
with tab4:
    with card("trk_add"):
        sec("Add a job application", "Keep every application in one place")
        c1, c2, c3 = st.columns(3)
        company = c1.text_input("Company", key="t_company")
        jrole = c2.text_input("Role", key="t_role")
        status = c3.selectbox("Status", STATUSES, key="t_status")
        if st.button("➕ Add Application"):
            if company and jrole:
                run("INSERT INTO jobs(company, role, status) VALUES(?,?,?)", (company, jrole, status))
                st.rerun()
            else:
                st.warning("Please fill in both Company and Role.")

    st.write("")
    jobs2 = q("SELECT * FROM jobs")
    with card("trk_list"):
        sec("Your applications")
        if jobs2.empty:
            empty("📭", "No applications yet.", "Add your first one above.")
        else:
            st.markdown(jobs_table(jobs2), unsafe_allow_html=True)

    if not jobs2.empty:
        st.write("")
        with card("trk_edit"):
            sec("Update status or delete")
            opts = {f"{r.id} - {r.company} ({r.role})": r.id for r in jobs2.itertuples()}
            sel = st.selectbox("Select an application", list(opts), key="t_sel")
            d1, d2, d3 = st.columns(3)
            new_status = d1.selectbox("New status", STATUSES, key="t_new")
            d2.write("")
            d3.write("")
            if d2.button("🔄 Update Status"):
                run("UPDATE jobs SET status=? WHERE id=?", (new_status, int(opts[sel])))
                st.rerun()
            if d3.button("🗑️ Delete"):
                run("DELETE FROM jobs WHERE id=?", (int(opts[sel]),))
                st.rerun()

# ================= Skills & Tasks =================
with tab5:
    sk, tk = st.columns(2)
    with sk:
        with card("skills_form"):
            sec("Skill tracker", "Rate yourself and watch your skills grow")
            sname = st.text_input("Skill name", key="s_name")
            slevel = st.slider("Level (%)", 0, 100, 50, key="s_level")
            if st.button("💾 Save Skill"):
                if sname.strip():
                    ex = q("SELECT id FROM skills WHERE lower(name)=?", (sname.strip().lower(),))
                    if ex.empty:
                        run("INSERT INTO skills(name, level) VALUES(?,?)", (sname.strip(), slevel))
                    else:
                        run("UPDATE skills SET level=? WHERE id=?", (slevel, int(ex["id"].iloc[0])))
                    st.rerun()
            sk_df = q("SELECT * FROM skills")
            if sk_df.empty:
                empty("🧠", "No skills yet.", "Add your first skill above.")
            else:
                st.markdown(
                    "".join(bar(r.name, int(r.level)) for r in sk_df.itertuples()),
                    unsafe_allow_html=True,
                )
    with tk:
        with card("tasks_form"):
            sec("Career tasks", "Tick off tasks as you complete them")
            title = st.text_input("New task", key="k_title")
            if st.button("➕ Add Task"):
                if title.strip():
                    run("INSERT INTO tasks(title, done) VALUES(?,0)", (title.strip(),))
                    st.rerun()
            tk_df = q("SELECT * FROM tasks")
            if tk_df.empty:
                empty("📝", "No tasks yet.", "Add your first task above.")
            for r in tk_df.itertuples():
                val = st.checkbox(r.title, value=bool(r.done), key=f"task_{r.id}")
                if val != bool(r.done):
                    run("UPDATE tasks SET done=? WHERE id=?", (1 if val else 0, int(r.id)))
                    st.rerun()