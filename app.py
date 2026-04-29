"""
app.py — CRAG Career Advisor
Light-theme Streamlit web application with file upload support.
"""

import io
import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from crag_engine import CRAGEngine

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CRAG Career Advisor",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS (Light Theme) ──────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:ital,wght@0,300;0,400;0,500;1,400&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;1,9..40,300&display=swap');

/* ── Base ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stApp"] {
    background-color: #f4f6fb !important;
    color: #1a1f3a !important;
    font-family: 'DM Sans', sans-serif !important;
}

/* ── Hide chrome ── */
#MainMenu, footer, header, [data-testid="stToolbar"],
[data-testid="collapsedControl"] { display: none !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #eef0f7; }
::-webkit-scrollbar-thumb { background: #c5cbe8; border-radius: 3px; }

/* ── Main container ── */
.block-container {
    padding: 2rem 2.5rem 4rem !important;
    max-width: 1400px !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e4e7f2 !important;
    box-shadow: 2px 0 12px rgba(26,31,58,0.04) !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding: 2rem 1.25rem !important;
}

/* ── Hero ── */
.hero-wrap {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    padding: 2rem 0 1.75rem;
    border-bottom: 1px solid #e4e7f2;
    margin-bottom: 2rem;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3rem;
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: -0.04em;
    background: linear-gradient(135deg, #1a1f3a 0%, #2563eb 60%, #0ea5e9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
}
.hero-sub {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: #9399b8;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-top: 0.55rem;
}
.hero-badge {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #2563eb;
    background: #eff4ff;
    border: 1px solid #bfcfff;
    border-radius: 4px;
    padding: 0.4rem 0.85rem;
    display: inline-block;
}

/* ── Step chips ── */
.step-row { display: flex; gap: 0.45rem; margin: 0.75rem 0 1.75rem; flex-wrap: wrap; }
.step-chip {
    font-family: 'DM Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.06em;
    color: #2563eb;
    background: #eff4ff;
    border: 1px solid #bfcfff;
    border-radius: 3px;
    padding: 0.22rem 0.6rem;
}

/* ── Metric cards ── */
.metric-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.75rem;
}
.metric-card {
    background: #ffffff;
    border: 1px solid #e4e7f2;
    border-radius: 14px;
    padding: 1.35rem 1.4rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(26,31,58,0.05);
    transition: box-shadow 0.2s, border-color 0.2s;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #2563eb, #0ea5e9);
    border-radius: 14px 14px 0 0;
}
.metric-card:hover { box-shadow: 0 6px 20px rgba(37,99,235,0.1); border-color: #c5cbe8; }
.metric-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.63rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #9399b8;
    margin-bottom: 0.5rem;
}
.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.85rem;
    font-weight: 700;
    line-height: 1.1;
    color: #1a1f3a;
}
.metric-value.blue   { color: #2563eb; }
.metric-value.green  { color: #16a34a; }
.metric-value.amber  { color: #d97706; }
.metric-value.red    { color: #dc2626; }
.metric-sub { font-size: 0.7rem; color: #9399b8; margin-top: 0.3rem; font-family: 'DM Mono', monospace; }

/* ── Grade badges ── */
.grade-badge {
    display: inline-flex;
    align-items: center;
    padding: 0.25rem 0.7rem;
    border-radius: 4px;
    font-family: 'DM Mono', monospace;
    font-size: 0.66rem;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.grade-CORRECT   { background: #dcfce7; border: 1px solid #86efac; color: #16a34a; }
.grade-AMBIGUOUS { background: #fef9c3; border: 1px solid #fde047; color: #a16207; }
.grade-INCORRECT { background: #fee2e2; border: 1px solid #fca5a5; color: #dc2626; }

/* ── Section headers ── */
.section-header { display: flex; align-items: center; gap: 0.75rem; margin: 1.75rem 0 1rem; }
.section-header-line { flex: 1; height: 1px; background: linear-gradient(90deg, #e4e7f2, transparent); }
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #9399b8;
}

/* ── Skill pills ── */
.pills-wrap { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.5rem; }
.pill {
    font-family: 'DM Mono', monospace;
    font-size: 0.67rem;
    padding: 0.25rem 0.6rem;
    border-radius: 4px;
    letter-spacing: 0.03em;
}
.pill-have  { background: #eff4ff; border: 1px solid #bfcfff; color: #2563eb; }
.pill-gap   { background: #fee2e2; border: 1px solid #fca5a5; color: #dc2626; }
.pill-added { background: #dcfce7; border: 1px solid #86efac; color: #16a34a; }

/* ── ATS track ── */
.ats-track { width:100%; height:7px; background:#eef0f7; border-radius:4px; overflow:hidden; margin:0.5rem 0 0.25rem; }
.ats-fill  { height:100%; border-radius:4px; transition:width 0.5s ease; }

/* ── Info panel ── */
.info-panel {
    background: #f8f9ff;
    border: 1px solid #e4e7f2;
    border-left: 3px solid #2563eb;
    border-radius: 0 8px 8px 0;
    padding: 0.9rem 1.1rem;
    font-size: 0.78rem;
    color: #4a5080;
    line-height: 1.65;
    margin: 0.75rem 0;
}
.info-panel strong { color: #1a1f3a; font-weight: 600; }

/* ── Upload zone (Streamlit file uploader override) ── */
[data-testid="stFileUploader"] {
    background: #ffffff !important;
    border: 2px dashed #bfcfff !important;
    border-radius: 14px !important;
    padding: 0.5rem !important;
    transition: border-color 0.2s, background 0.2s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: #2563eb !important;
    background: #f5f8ff !important;
}
[data-testid="stFileUploadDropzone"] {
    background: transparent !important;
    border: none !important;
}
[data-testid="stFileUploadDropzone"] p {
    color: #9399b8 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
}

/* ── Text area ── */
.stTextArea textarea {
    background: #ffffff !important;
    border: 1px solid #e4e7f2 !important;
    border-radius: 10px !important;
    color: #1a1f3a !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
    line-height: 1.65 !important;
    padding: 1rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
    box-shadow: 0 2px 4px rgba(26,31,58,0.04) !important;
}
.stTextArea textarea:focus {
    border-color: #2563eb !important;
    box-shadow: 0 0 0 3px rgba(37,99,235,0.08) !important;
}
.stTextArea textarea::placeholder { color: #c5cbe8 !important; }

/* ── Tabs ── */
[data-testid="stTabs"] [role="tablist"] {
    border-bottom: 2px solid #e4e7f2 !important;
    gap: 0.15rem !important;
    background: transparent !important;
}
[data-testid="stTabs"] [role="tab"] {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.7rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: #9399b8 !important;
    padding: 0.6rem 1.1rem !important;
    border: none !important;
    border-radius: 6px 6px 0 0 !important;
    transition: color 0.2s, background 0.2s !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: #2563eb !important;
    border-bottom: 2px solid #2563eb !important;
    background: #eff4ff !important;
}
[data-testid="stTabs"] [role="tab"]:hover { color: #2563eb !important; background: #f5f8ff !important; }

/* ── Buttons ── */
.stButton > button {
    background: #ffffff !important;
    border: 1px solid #e4e7f2 !important;
    color: #4a5080 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.08em !important;
    border-radius: 7px !important;
    padding: 0.45rem 1rem !important;
    width: 100% !important;
    transition: all 0.18s !important;
    box-shadow: 0 1px 3px rgba(26,31,58,0.06) !important;
}
.stButton > button:hover {
    border-color: #2563eb !important;
    color: #2563eb !important;
    background: #eff4ff !important;
    box-shadow: 0 3px 10px rgba(37,99,235,0.12) !important;
}

/* ── Progress / spinner ── */
.stProgress > div > div { background: linear-gradient(90deg, #2563eb, #0ea5e9) !important; }
.stSpinner > div { border-top-color: #2563eb !important; }

/* ── Sidebar typography ── */
.sidebar-logo {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #1a1f3a;
    margin-bottom: 0.15rem;
}
.sidebar-version {
    font-family: 'DM Mono', monospace;
    font-size: 0.6rem;
    color: #c5cbe8;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 1.75rem;
}
.sidebar-section {
    font-family: 'DM Mono', monospace;
    font-size: 0.6rem;
    color: #c5cbe8;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin: 1.5rem 0 0.6rem;
    padding-bottom: 0.35rem;
    border-bottom: 1px solid #eef0f7;
}
.sidebar-stat {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.32rem 0;
    border-bottom: 1px solid #f4f6fb;
}
.sidebar-stat-label { font-size: 0.7rem; color: #9399b8; font-family: 'DM Mono', monospace; }
.sidebar-stat-val   { font-size: 0.7rem; color: #2563eb; font-family: 'DM Mono', monospace; font-weight: 500; }

/* ── Input mode toggle ── */
.stRadio > div { gap: 0.5rem !important; }
.stRadio label { font-family: 'DM Mono', monospace !important; font-size: 0.74rem !important; color: #4a5080 !important; }

/* ── Divider ── */
hr { border-color: #e4e7f2 !important; margin: 1.25rem 0 !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    border: 1px solid #e4e7f2 !important;
    border-radius: 10px !important;
    background: #ffffff !important;
}

/* ── Mode selector buttons ── */
div[data-testid="column"] button[kind="secondary"] {
    font-size: 0.78rem !important;
    padding: 0.6rem 1rem !important;
    font-weight: 500 !important;
}

/* ── Analyze button (primary — always first narrow column) ── */
div[data-testid="column"]:has(button[data-testid="baseButton-secondary"]):first-of-type .stButton > button {
    background: linear-gradient(135deg, #2563eb, #0ea5e9) !important;
    border: none !important;
    color: #ffffff !important;
    font-weight: 500 !important;
    box-shadow: 0 4px 14px rgba(37,99,235,0.3) !important;
}

/* Target the Analyze button by its unique label approach */
.analyze-btn-wrap button {
    background: linear-gradient(135deg, #2563eb, #0ea5e9) !important;
    border: none !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 0.8rem !important;
    box-shadow: 0 4px 14px rgba(37,99,235,0.3) !important;
}
.analyze-btn-wrap button:hover {
    box-shadow: 0 6px 20px rgba(37,99,235,0.4) !important;
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

# ── File parsing helpers ───────────────────────────────────────────────────────
def extract_text_from_file(uploaded_file) -> str:
    """Extract plain text from TXT, PDF, or DOCX uploads."""
    name = uploaded_file.name.lower()
    raw  = uploaded_file.read()

    if name.endswith(".txt"):
        return raw.decode("utf-8", errors="ignore")

    elif name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join(
                page.extract_text() or "" for page in reader.pages
            )
        except ImportError:
            st.error("Install `pypdf` to read PDF files: `pip install pypdf`")
            return ""

    elif name.endswith(".docx"):
        try:
            from docx import Document
            doc   = Document(io.BytesIO(raw))
            return "\n".join(p.text for p in doc.paragraphs)
        except ImportError:
            st.error("Install `python-docx` to read DOCX files: `pip install python-docx`")
            return ""

    else:
        st.error("Unsupported file type. Please upload TXT, PDF, or DOCX.")
        return ""

# ── Sample Resumes ─────────────────────────────────────────────────────────────
SAMPLES = {
    "💻 Software Engineer": """John Doe | john@email.com | github.com/johndoe

SUMMARY
Experienced software engineer with 5+ years building scalable web applications and data pipelines.
Strong background in Python, Java, and cloud infrastructure.

SKILLS
Languages: Python, Java, JavaScript, SQL, C++
Frameworks: React, Node.js, Django, FastAPI
Cloud: AWS, Azure, Docker, Kubernetes, Git
Data: Machine learning, deep learning, NLP, TensorFlow, data analysis
Practices: Agile, Scrum, DevOps, REST APIs, microservices

EXPERIENCE
Senior Software Engineer — TechCorp (2021–Present)
- Built ML pipelines processing 10M+ records/day using Python and Spark
- Led migration to Kubernetes, reducing infrastructure costs by 35%
- Implemented NLP-based document classification system (94% accuracy)

Software Engineer — StartupXYZ (2019–2021)
- Developed React frontend with 100k+ monthly active users
- Designed RESTful APIs using Django and PostgreSQL

EDUCATION
B.Tech Computer Science — IIT Bombay (2019)""",

    "📊 Financial Analyst": """Sarah Chen | sarah.chen@email.com

SUMMARY
CFA Level II candidate with 4 years in equity research and financial modeling.
Expertise in DCF valuation, financial statement analysis, and portfolio management.

SKILLS
Financial modeling, DCF analysis, Excel (advanced), Bloomberg Terminal
SQL, Python for data analysis, financial reporting, GAAP/IFRS
Risk management, portfolio management, investment research, valuation
Budgeting, forecasting, auditing, taxation

EXPERIENCE
Financial Analyst — Goldman Capital (2022–Present)
- Built 50+ DCF and comparable company analysis models for M&A transactions
- Prepared weekly investment reports using Bloomberg and Excel
- Managed $120M equity portfolio with 18% annual return

Junior Analyst — KPMG Advisory (2020–2022)
- Assisted in financial due diligence for 12 M&A deals worth $2B+

EDUCATION
MBA Finance — Wharton School (2020) | CFA Level II Candidate""",

    "🧑‍💼 HR Manager": """Priya Sharma | priya.sharma@email.com

PROFILE
Strategic HR professional with 6 years of experience in talent acquisition,
performance management, and organizational development.

SKILLS
Recruitment & Talent Acquisition | Onboarding | Performance Management
HRIS (SAP, Workday) | Payroll | Employee Relations | Labor Law
Training & Development | Compensation & Benefits | Succession Planning | Excel

EXPERIENCE
HR Manager — GlobalTech India (2021–Present)
- Leads end-to-end recruitment for 200+ positions annually
- Implemented Workday HRIS reducing admin time by 40%
- Manages payroll for 800+ employees ensuring full compliance

HR Business Partner — InfoSys HR (2018–2021)
- Reduced attrition by 22% through engagement programs

EDUCATION
MBA HRM — XLRI Jamshedpur (2018) | SHRM-CP Certified""",

    "🎨 UX Designer": """Alex Rivera | alex@designportfolio.io

ABOUT
Senior UX/UI Designer with 5 years creating user-centered digital products.

SKILLS
Figma, Sketch, Photoshop, Illustrator, InDesign, After Effects
UI/UX design, wireframing, prototyping, user research, usability testing
Typography, color theory, branding, motion graphics, accessibility (WCAG)

EXPERIENCE
Senior UX Designer — ProductStudio (2022–Present)
- Led redesign improving task completion rate by 45%
- Built design system with 200+ components in Figma
- Conducted 50+ user interviews

EDUCATION
B.Des Visual Communication — NID Ahmedabad (2019)""",
}

# ── Engine ─────────────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def get_engine():
    engine = CRAGEngine()
    engine.load()
    return engine

# ── Plotly theme ───────────────────────────────────────────────────────────────
PL = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Mono, monospace", color="#9399b8", size=11),
    margin=dict(l=0, r=0, t=10, b=0),
    # showlegend intentionally omitted — each chart sets it explicitly
)

def chart_top_matches(top_k):
    cats   = [m["category"].replace("-", " ").title() for m in top_k]
    scores = [m["score"] for m in top_k]
    colors = ["#2563eb" if i == 0 else "#bfcfff" for i in range(len(scores))]
    fig = go.Figure(go.Bar(
        x=scores, y=cats, orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{s:.3f}" for s in scores],
        textposition="outside",
        textfont=dict(size=10, color="#9399b8"),
        hovertemplate="<b>%{y}</b><br>Score: %{x:.4f}<extra></extra>",
    ))
    fig.update_layout(
        **PL, showlegend=False, height=220,
        xaxis=dict(range=[0, max(scores)*1.28], showgrid=True,
                   gridcolor="#eef0f7", zeroline=False,
                   tickfont=dict(size=9, color="#c5cbe8")),
        yaxis=dict(showgrid=False, autorange="reversed",
                   tickfont=dict(size=10, color="#4a5080")),
        bargap=0.35,
    )
    return fig

def chart_all_industries(all_jd):
    df = pd.DataFrame(all_jd).sort_values("sbert_score", ascending=True)
    df["cat"] = df["category"].str.replace("-", " ").str.title()
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["sbert_score"], y=df["cat"], orientation="h",
        name="SBERT", marker_color="#bfcfff",
        hovertemplate="%{y}: %{x:.3f}<extra>SBERT</extra>",
    ))
    fig.add_trace(go.Bar(
        x=df["tfidf_score"], y=df["cat"], orientation="h",
        name="TF-IDF", marker_color="#dbeafe",
        hovertemplate="%{y}: %{x:.3f}<extra>TF-IDF</extra>",
    ))
    fig.update_layout(
        **PL, height=660, barmode="overlay", showlegend=True,
        legend=dict(x=0.75, y=0.02, font=dict(size=10, color="#9399b8"),
                    bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(range=[0, 1], showgrid=True, gridcolor="#eef0f7",
                   zeroline=False, tickfont=dict(size=9, color="#c5cbe8")),
        yaxis=dict(showgrid=False, tickfont=dict(size=9.5, color="#4a5080")),
        bargap=0.25,
    )
    return fig

def chart_skill_donut(match_pct):
    fig = go.Figure(go.Pie(
        values=[match_pct, 100 - match_pct],
        labels=["Matched", "Gap"],
        hole=0.72,
        marker=dict(colors=["#2563eb", "#eef0f7"], line=dict(width=0)),
        textinfo="none",
        hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
    ))
    fig.add_annotation(
        text=f"<b>{match_pct:.0f}%</b>",
        x=0.5, y=0.56,
        font=dict(size=26, color="#1a1f3a", family="Syne, sans-serif"),
        showarrow=False,
    )
    fig.add_annotation(
        text="match",
        x=0.5, y=0.38,
        font=dict(size=11, color="#9399b8", family="DM Mono, monospace"),
        showarrow=False,
    )
    fig.update_layout(**PL, showlegend=False, height=200)
    return fig

def chart_ats_gauge(before, after):
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=after * 100,
        delta=dict(reference=before * 100,
                   increasing=dict(color="#16a34a"),
                   decreasing=dict(color="#dc2626"),
                   valueformat=".1f", suffix="%"),
        number=dict(suffix="%", font=dict(size=34, color="#1a1f3a",
                                           family="Syne, sans-serif")),
        gauge=dict(
            axis=dict(range=[0, 100], tickwidth=1, tickcolor="#eef0f7",
                      tickfont=dict(size=9, color="#c5cbe8")),
            bar=dict(color="#2563eb", thickness=0.22),
            bgcolor="#f4f6fb",
            borderwidth=0,
            steps=[
                dict(range=[0, 40],  color="#eef0f7"),
                dict(range=[40, 70], color="#e8eeff"),
                dict(range=[70, 100], color="#dbeafe"),
            ],
            threshold=dict(line=dict(color="#d97706", width=2),
                           thickness=0.75, value=before * 100),
        ),
    ))
    fig.update_layout(**PL, showlegend=False, height=220)
    return fig

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">◈ CRAG Advisor</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-version">v2.1 · Career Intelligence</div>', unsafe_allow_html=True)

    with st.spinner("Loading engine…"):
        engine = get_engine()

    st.markdown('<div class="sidebar-section">Engine Status</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="sidebar-stat"><span class="sidebar-stat-label">SBERT Model</span><span class="sidebar-stat-val">✓ Ready</span></div>
    <div class="sidebar-stat"><span class="sidebar-stat-label">TF-IDF</span><span class="sidebar-stat-val">✓ Fitted</span></div>
    <div class="sidebar-stat"><span class="sidebar-stat-label">Industries</span><span class="sidebar-stat-val">24</span></div>
    <div class="sidebar-stat"><span class="sidebar-stat-label">Skill Terms</span><span class="sidebar-stat-val">200+</span></div>
    <div class="sidebar-stat"><span class="sidebar-stat-label">Retrieval Modes</span><span class="sidebar-stat-val">3 (CRAG)</span></div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">Sample Resumes</div>', unsafe_allow_html=True)
    for label in SAMPLES:
        if st.button(label, key=f"sample_{label}"):
            st.session_state["resume_text"] = SAMPLES[label].strip()
            st.session_state["input_mode"]  = "✏️  Paste Text"

    st.markdown('<div class="sidebar-section">Configuration</div>', unsafe_allow_html=True)
    top_k = st.slider("Top K matches", 3, 10, 5)

    st.markdown('<div class="sidebar-section">About</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="info-panel" style="font-size:0.69rem;">
        <strong>CRAG</strong> = Corrective RAG. Grades retrieval confidence
        and adapts strategy: SBERT for semantic matches, TF-IDF for keyword
        fallback, Ensemble for ambiguous cases.
    </div>
    """, unsafe_allow_html=True)

# ── Main ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrap">
  <div>
    <div class="hero-title">Career<br>Intelligence</div>
    <div class="hero-sub">Corrective RAG · Semantic Analysis · ATS Optimization</div>
  </div>
  <div style="text-align:right;padding-top:0.5rem;">
    <div class="hero-badge">◈ CRAG Engine Active</div>
    <div style="font-family:'DM Mono',monospace;font-size:0.6rem;color:#c5cbe8;margin-top:0.5rem;">
      SBERT + TF-IDF Ensemble · 24 Industries
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="step-row">
  <div class="step-chip">① SBERT Retrieval</div>
  <div class="step-chip">② TF-IDF Retrieval</div>
  <div class="step-chip">③ Relevance Grading</div>
  <div class="step-chip">④ Corrective Retrieval</div>
  <div class="step-chip">⑤ Knowledge Refinement</div>
  <div class="step-chip">⑥ Skill Gap Analysis</div>
  <div class="step-chip">⑦ ATS Optimization</div>
</div>
""", unsafe_allow_html=True)

# ── Analysis mode selector ─────────────────────────────────────────────────────
st.markdown("""
<div style="font-family:'DM Mono',monospace;font-size:0.62rem;color:#9399b8;
            letter-spacing:0.14em;text-transform:uppercase;margin-bottom:0.75rem;">
    Select Analysis Mode
</div>
""", unsafe_allow_html=True)

mode_col1, mode_col2, mode_spacer = st.columns([3, 3, 4])
with mode_col1:
    lib_btn = st.button(
        "🏭  Industry Library",
        key="btn_library",
        use_container_width=True,
        help="Match your resume against 24 pre-built industry profiles",
    )
with mode_col2:
    jd_btn = st.button(
        "🎯  Match Against My JD",
        key="btn_custom_jd",
        use_container_width=True,
        help="Upload a specific Job Description and match your resume to it",
    )

# Toggle state
if lib_btn:
    st.session_state["analysis_mode"] = "library"
if jd_btn:
    st.session_state["analysis_mode"] = "custom_jd"
if "analysis_mode" not in st.session_state:
    st.session_state["analysis_mode"] = "library"

use_custom_jd = st.session_state["analysis_mode"] == "custom_jd"

# Active mode indicator
st.markdown(f"""
<div style="display:flex;align-items:center;gap:0.6rem;margin:0.5rem 0 1.25rem;">
  <div style="width:8px;height:8px;border-radius:50%;background:{'#2563eb' if not use_custom_jd else '#9399b8'};"></div>
  <span style="font-family:'DM Mono',monospace;font-size:0.7rem;color:{'#2563eb' if not use_custom_jd else '#9399b8'};font-weight:{'600' if not use_custom_jd else '400'};">
    Industry Library (24 categories)
  </span>
  <span style="font-family:'DM Mono',monospace;font-size:0.7rem;color:#c5cbe8;margin:0 0.25rem;">·</span>
  <div style="width:8px;height:8px;border-radius:50%;background:{'#2563eb' if use_custom_jd else '#9399b8'};"></div>
  <span style="font-family:'DM Mono',monospace;font-size:0.7rem;color:{'#2563eb' if use_custom_jd else '#9399b8'};font-weight:{'600' if use_custom_jd else '400'};">
    Custom JD Match {'✓ Active' if use_custom_jd else ''}
  </span>
</div>
""", unsafe_allow_html=True)

# ── Input panels ───────────────────────────────────────────────────────────────
# In Custom JD mode show two side-by-side panels; otherwise single resume panel.
if use_custom_jd:
    col_resume, col_jd = st.columns(2, gap="large")
else:
    col_resume = st.container()
    col_jd     = None

# ── Resume panel ───────────────────────────────────────────────────────────────
with col_resume:
    st.markdown("""
    <div style="font-family:'DM Mono',monospace;font-size:0.62rem;color:#9399b8;
                letter-spacing:0.12em;text-transform:uppercase;margin-bottom:0.45rem;">
        Resume
    </div>""", unsafe_allow_html=True)

    input_mode = st.radio(
        "Resume input method",
        ["📁  Upload File", "✏️  Paste Text"],
        horizontal=True,
        index=0 if st.session_state.get("input_mode", "📁  Upload File") == "📁  Upload File" else 1,
        label_visibility="collapsed",
        key="input_mode",
    )

    resume_text = ""
    if input_mode == "📁  Upload File":
        uploaded_resume = st.file_uploader(
            "Resume file", type=["pdf", "docx", "txt"],
            label_visibility="collapsed",
            key="resume_uploader",
            help="PDF, DOCX, or TXT",
        )
        if uploaded_resume:
            with st.spinner(f"Reading {uploaded_resume.name}…"):
                extracted = extract_text_from_file(uploaded_resume)
            if extracted.strip():
                st.session_state["resume_text"] = extracted
                wc = len(extracted.split())
                st.markdown(f'<div style="font-family:\'DM Mono\',monospace;font-size:0.67rem;color:#16a34a;margin-top:0.4rem;">✓ {wc} words from <strong>{uploaded_resume.name}</strong></div>', unsafe_allow_html=True)
                with st.expander("Preview", expanded=False):
                    st.text(extracted[:1000] + ("…" if len(extracted) > 1000 else ""))
            else:
                st.warning("Could not extract text. Try pasting instead.", icon="⚠️")
        resume_text = st.session_state.get("resume_text", "")
    else:
        resume_text = st.text_area(
            "Paste resume",
            value=st.session_state.get("resume_text", ""),
            height=240,
            placeholder="Paste your full resume here…",
            label_visibility="collapsed",
            key="resume_paste",
        )
        if resume_text:
            st.session_state["resume_text"] = resume_text

# ── JD panel (Custom JD mode only) ────────────────────────────────────────────
jd_text = ""
if use_custom_jd and col_jd is not None:
    with col_jd:
        st.markdown("""
        <div style="font-family:'DM Mono',monospace;font-size:0.62rem;color:#9399b8;
                    letter-spacing:0.12em;text-transform:uppercase;margin-bottom:0.45rem;">
            Job Description
        </div>""", unsafe_allow_html=True)

        jd_input_mode = st.radio(
            "JD input method",
            ["📁  Upload File", "✏️  Paste Text"],
            horizontal=True,
            label_visibility="collapsed",
            key="jd_input_mode",
        )

        if jd_input_mode == "📁  Upload File":
            uploaded_jd = st.file_uploader(
                "JD file", type=["pdf", "docx", "txt"],
                label_visibility="collapsed",
                key="jd_uploader",
                help="PDF, DOCX, or TXT",
            )
            if uploaded_jd:
                with st.spinner(f"Reading {uploaded_jd.name}…"):
                    jd_extracted = extract_text_from_file(uploaded_jd)
                if jd_extracted.strip():
                    st.session_state["jd_text"] = jd_extracted
                    wc = len(jd_extracted.split())
                    st.markdown(f'<div style="font-family:\'DM Mono\',monospace;font-size:0.67rem;color:#16a34a;margin-top:0.4rem;">✓ {wc} words from <strong>{uploaded_jd.name}</strong></div>', unsafe_allow_html=True)
                    with st.expander("Preview", expanded=False):
                        st.text(jd_extracted[:1000] + ("…" if len(jd_extracted) > 1000 else ""))
                else:
                    st.warning("Could not extract text. Try pasting instead.", icon="⚠️")
            jd_text = st.session_state.get("jd_text", "")
        else:
            jd_text = st.text_area(
                "Paste JD",
                value=st.session_state.get("jd_text", ""),
                height=240,
                placeholder="Paste the job description here — include responsibilities, requirements, and preferred skills…",
                label_visibility="collapsed",
                key="jd_paste",
            )
            if jd_text:
                st.session_state["jd_text"] = jd_text

# ── Analyze button ─────────────────────────────────────────────────────────────
col_btn, col_info = st.columns([2, 8])
with col_btn:
    btn_label = "🎯  Match JD" if use_custom_jd else "◈  Analyze Resume"
    analyze   = st.button(btn_label, use_container_width=True)
with col_info:
    wc_r = len(resume_text.split()) if resume_text.strip() else 0
    wc_j = len(jd_text.split())    if jd_text.strip()     else 0
    if use_custom_jd:
        r_ok  = wc_r > 10
        j_ok  = wc_j > 10
        color = "#16a34a" if (r_ok and j_ok) else "#d97706"
        msg   = f"Resume: {wc_r}w  ·  JD: {wc_j}w  ·  {'✓ Ready' if (r_ok and j_ok) else 'Both inputs required'}"
    else:
        color = "#16a34a" if wc_r > 50 else "#d97706" if wc_r > 10 else "#c5cbe8"
        msg   = f"{wc_r} words · {'✓ Ready to analyze' if wc_r > 30 else 'Add more content for best results'}"
    st.markdown(
        f'<div style="font-family:\'DM Mono\',monospace;font-size:0.68rem;'
        f'color:{color};padding-top:0.65rem;">{msg}</div>',
        unsafe_allow_html=True,
    )

# ── Run analysis ───────────────────────────────────────────────────────────────
if analyze:
    if not resume_text.strip() or len(resume_text.split()) < 10:
        st.warning("Please provide a resume with at least a few sentences.", icon="⚠️")
        st.stop()

    if use_custom_jd:
        if not jd_text.strip() or len(jd_text.split()) < 5:
            st.warning("Please provide a Job Description to match against.", icon="⚠️")
            st.stop()
        with st.spinner("Matching resume against JD…"):
            result = engine.analyze_against_jd(resume_text, jd_text)
    else:
        with st.spinner("Running CRAG pipeline…"):
            result = engine.analyze(resume_text, top_k=top_k)

    st.session_state["result"] = result
    # Clear stale result when mode changes
    st.session_state["last_mode"] = "custom_jd" if use_custom_jd else "library"

# Clear result if user switches modes to avoid rendering wrong layout
if st.session_state.get("last_mode") and (
    (use_custom_jd and st.session_state["last_mode"] == "library") or
    (not use_custom_jd and st.session_state["last_mode"] == "custom_jd")
):
    st.session_state.pop("result", None)
    st.session_state["last_mode"] = "custom_jd" if use_custom_jd else "library"

result = st.session_state.get("result", None)

# ── Results ────────────────────────────────────────────────────────────────────
def _ats_bars(ats_before, ats_after, ats_delta):
    for lbl, val, col in [("Before", ats_before, "#bfcfff"), ("After", ats_after, "#2563eb")]:
        st.markdown(f"""
        <div style="margin-bottom:0.65rem;">
          <div style="display:flex;justify-content:space-between;margin-bottom:3px;">
            <span style="font-family:'DM Mono',monospace;font-size:0.69rem;color:#9399b8;">{lbl}</span>
            <span style="font-family:'DM Mono',monospace;font-size:0.69rem;color:#6b7494;">{val:.4f}</span>
          </div>
          <div class="ats-track"><div class="ats-fill" style="width:{val*100:.1f}%;background:{col};"></div></div>
        </div>""", unsafe_allow_html=True)
    dc = "#16a34a" if ats_delta >= 0 else "#dc2626"
    st.markdown(f'<div style="font-family:\'DM Mono\',monospace;font-size:0.72rem;color:{dc};'
                f'text-align:center;margin-top:0.5rem;">{"▲" if ats_delta>=0 else "▼"} {abs(ats_delta):.4f} improvement</div>',
                unsafe_allow_html=True)

def _skill_cols(transferable, skill_gap, match_pct, extra_label=None, extra_skills=None):
    c3, c4 = st.columns(2, gap="large")
    with c3:
        st.markdown('<div class="section-header"><span class="section-title">Skills You Have</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
        if transferable:
            st.markdown('<div class="pills-wrap">' + "".join(f'<span class="pill pill-have">{s}</span>' for s in transferable) + '</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-panel">No matching skills detected.</div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="section-header"><span class="section-title">Skills to Develop</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
        if skill_gap:
            st.markdown('<div class="pills-wrap">' + "".join(f'<span class="pill pill-gap">{s}</span>' for s in skill_gap) + '</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-panel" style="border-left-color:#16a34a;">No significant skill gaps detected.</div>', unsafe_allow_html=True)
    if extra_label and extra_skills:
        st.markdown(f'<div class="section-header"><span class="section-title">{extra_label}</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
        st.markdown('<div class="pills-wrap">' + "".join(f'<span class="pill pill-have">{s}</span>' for s in extra_skills) + '</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="info-panel" style="margin-top:1.25rem;">
        <strong>Summary:</strong> {len(transferable)} transferable skills, {len(skill_gap)} to acquire.
        Current match: <strong>{match_pct:.0f}%</strong>.
    </div>""", unsafe_allow_html=True)

if result:
    grade      = result["crag_grade"]
    match_pct  = result["match_pct"]
    gap_size   = result["gap_size"]
    ats_before = result["ats_before"]
    ats_after  = result["ats_after"]
    ats_delta  = result["ats_delta"]
    mp_color   = "green" if match_pct >= 60 else "amber" if match_pct >= 35 else "red"
    is_custom  = result.get("mode") == "custom_jd"

    # ── Custom JD results ──────────────────────────────────────────────────────
    if is_custom:
        sbert_score    = result["sbert_score"]
        tfidf_score    = result["tfidf_score"]
        ensemble_score = result["ensemble_score"]
        closest_cat    = result["closest_category"].replace("-", " ").title()

        st.markdown(f"""
        <div class="metric-row">
          <div class="metric-card">
            <div class="metric-label">Closest Industry</div>
            <div class="metric-value blue" style="font-size:1.35rem;">{closest_cat}</div>
            <div class="metric-sub">nearest library category</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Semantic Match</div>
            <div class="metric-value">{sbert_score:.4f}</div>
            <div class="metric-sub"><span class="grade-badge grade-{grade}">{grade}</span></div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Skill Match</div>
            <div class="metric-value {mp_color}">{match_pct:.0f}%</div>
            <div class="metric-sub">{len(result['transferable'])} matched · {gap_size} gaps</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">ATS Improvement</div>
            <div class="metric-value green">+{ats_delta:.3f}</div>
            <div class="metric-sub">{ats_before:.3f} → {ats_after:.3f}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Score breakdown row
        st.markdown(f"""
        <div style="display:flex;gap:1.5rem;margin-bottom:1rem;font-family:'DM Mono',monospace;font-size:0.68rem;">
          <span style="color:#2563eb;">◈ SBERT: {sbert_score:.4f}</span>
          <span style="color:#7c3aed;">◉ TF-IDF: {tfidf_score:.4f}</span>
          <span style="color:#d97706;">◇ Ensemble: {ensemble_score:.4f}</span>
          <span style="color:#9399b8;">Resume: {result['word_count_resume']}w &nbsp;·&nbsp; JD: {result['word_count_jd']}w</span>
        </div>
        """, unsafe_allow_html=True)

        tab1, tab2, tab3 = st.tabs(["◇  Skill Analysis", "◉  ATS Optimizer", "◌  Raw Output"])

        with tab1:
            _skill_cols(result["transferable"], result["skill_gap"], match_pct,
                        extra_label="All JD Skills Detected",
                        extra_skills=result["jd_skills"])

        with tab2:
            c5, c6 = st.columns([2, 3], gap="large")
            with c5:
                st.markdown('<div class="section-header"><span class="section-title">ATS vs Uploaded JD</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
                st.plotly_chart(chart_ats_gauge(ats_before, ats_after), use_container_width=True, config={"displayModeBar": False})
                _ats_bars(ats_before, ats_after, ats_delta)
            with c6:
                st.markdown('<div class="section-header"><span class="section-title">Keywords Added</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
                if result["ats_terms_added"]:
                    st.markdown('<div class="pills-wrap">' + "".join(f'<span class="pill pill-added">{t}</span>' for t in result["ats_terms_added"]) + '</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="info-panel" style="border-left-color:#16a34a;">Your resume already matches the JD terminology perfectly.</div>', unsafe_allow_html=True)
                st.markdown("""
                <div class="info-panel" style="margin-top:1rem;">
                    <strong>How ATS score is calculated:</strong><br>
                    TF-IDF cosine similarity between your resume and the uploaded JD —
                    measured before and after injecting missing JD keywords.
                </div>""", unsafe_allow_html=True)

        with tab3:
            with st.expander("View full JSON output", expanded=False):
                st.json(result)

    # ── Library results ────────────────────────────────────────────────────────
    else:
        cat    = result["target_category"].replace("-", " ").title()
        score  = result["top_sim_score"]
        source = result["retrieval_source"]

        st.markdown(f"""
        <div class="metric-row">
          <div class="metric-card">
            <div class="metric-label">Best Match</div>
            <div class="metric-value blue" style="font-size:1.45rem;">{cat}</div>
            <div class="metric-sub">primary career path</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Similarity Score</div>
            <div class="metric-value">{score:.4f}</div>
            <div class="metric-sub"><span class="grade-badge grade-{grade}">{grade}</span></div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Skill Match</div>
            <div class="metric-value {mp_color}">{match_pct:.0f}%</div>
            <div class="metric-sub">{len(result['transferable'])} matched · {gap_size} gaps</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">ATS Improvement</div>
            <div class="metric-value green">+{ats_delta:.3f}</div>
            <div class="metric-sub">{ats_before:.3f} → {ats_after:.3f}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        src_map = {
            "SBERT_DIRECT":       ("◈ SBERT Direct",      "#2563eb"),
            "TFIDF_CORRECTIVE":   ("◇ TF-IDF Corrective", "#d97706"),
            "ENSEMBLE_AMBIGUOUS": ("◉ Ensemble Blend",    "#7c3aed"),
        }
        src_label, src_color = src_map.get(source, (source, "#9399b8"))
        st.markdown(
            f'<div style="font-family:\'DM Mono\',monospace;font-size:0.67rem;color:{src_color};'
            f'margin-bottom:0.25rem;">Retrieval: {src_label} &nbsp;·&nbsp; '
            f'{result["word_count"]} words analyzed</div>',
            unsafe_allow_html=True,
        )

        tab1, tab2, tab3, tab4 = st.tabs([
            "◈  Career Matches", "◇  Skill Analysis", "◉  ATS Optimizer", "◌  Full Report"
        ])

        with tab1:
            c1, c2 = st.columns([3, 2], gap="large")
            with c1:
                st.markdown('<div class="section-header"><span class="section-title">Top Career Matches</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
                st.plotly_chart(chart_top_matches(result["top_k_matches"]), use_container_width=True, config={"displayModeBar": False})
            with c2:
                st.markdown('<div class="section-header"><span class="section-title">Skill Coverage</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
                st.plotly_chart(chart_skill_donut(match_pct), use_container_width=True, config={"displayModeBar": False})
                st.markdown(f"""
                <div class="info-panel">
                    <strong>Primary Path:</strong> {cat}<br>
                    <strong>Grade:</strong> {grade} — {
                        'High confidence semantic match.' if grade == 'CORRECT'
                        else 'Moderate confidence — ensemble used.' if grade == 'AMBIGUOUS'
                        else 'Low confidence — keyword fallback used.'
                    }<br>
                    <strong>Score:</strong> {score:.4f}
                </div>""", unsafe_allow_html=True)
                st.markdown('<div class="section-header"><span class="section-title">Score Breakdown</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
                top_score = result["top_k_matches"][0]["score"]
                for m in result["top_k_matches"]:
                    pct  = m["score"] / max(top_score, 1e-9) * 100
                    name = m["category"].replace("-", " ").title()
                    is_t = m == result["top_k_matches"][0]
                    bc   = "#2563eb" if is_t else "#bfcfff"
                    st.markdown(f"""
                    <div style="margin-bottom:0.55rem;">
                      <div style="display:flex;justify-content:space-between;margin-bottom:2px;">
                        <span style="font-family:'DM Mono',monospace;font-size:0.69rem;color:{'#2563eb' if is_t else '#6b7494'};">{name}</span>
                        <span style="font-family:'DM Mono',monospace;font-size:0.69rem;color:#c5cbe8;">{m['score']:.4f}</span>
                      </div>
                      <div class="ats-track"><div class="ats-fill" style="width:{pct:.1f}%;background:{bc};"></div></div>
                    </div>""", unsafe_allow_html=True)

        with tab2:
            _skill_cols(result["transferable"], result["skill_gap"], match_pct,
                        extra_label="Refined JD Requirements",
                        extra_skills=result.get("refined_skills", []))

        with tab3:
            c5, c6 = st.columns([2, 3], gap="large")
            with c5:
                st.markdown('<div class="section-header"><span class="section-title">ATS Score</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
                st.plotly_chart(chart_ats_gauge(ats_before, ats_after), use_container_width=True, config={"displayModeBar": False})
                _ats_bars(ats_before, ats_after, ats_delta)
            with c6:
                st.markdown('<div class="section-header"><span class="section-title">Keywords Added by ATS Rewriter</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
                if result["ats_terms_added"]:
                    st.markdown('<div class="pills-wrap">' + "".join(f'<span class="pill pill-added">{t}</span>' for t in result["ats_terms_added"]) + '</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="info-panel" style="border-left-color:#16a34a;">Your resume already uses optimal ATS terminology.</div>', unsafe_allow_html=True)
                st.markdown("""
                <div class="info-panel">
                    <strong>Step 1 — Synonym Expansion:</strong> Abbreviations standardised
                    (e.g. <em>ml → machine learning</em>).<br><br>
                    <strong>Step 2 — Keyword Injection:</strong> Missing JD keywords appended.<br><br>
                    <strong>Step 3 — Score Comparison:</strong> TF-IDF similarity before vs after.
                </div>""", unsafe_allow_html=True)

        with tab4:
            st.markdown('<div class="section-header"><span class="section-title">All 24 Industry Scores</span><div class="section-header-line"></div></div>', unsafe_allow_html=True)
            st.plotly_chart(chart_all_industries(result["all_jd_scores"]), use_container_width=True, config={"displayModeBar": False})
            with st.expander("View full JSON output", expanded=False):
                st.json(result)

# ── Empty state ────────────────────────────────────────────────────────────────
else:
    mode_hint = "Upload your resume and a Job Description, then click 🎯 Match JD." if use_custom_jd else \
                "Upload a PDF / DOCX / TXT file, or paste your resume above."
    st.markdown(f"""
    <div style="text-align:center;padding:4rem 2rem;color:#c5cbe8;">
      <div style="font-family:'Syne',sans-serif;font-size:2.5rem;letter-spacing:-0.04em;
                  color:#e4e7f2;margin-bottom:0.75rem;">{'🎯' if use_custom_jd else '◈'}</div>
      <div style="font-family:'DM Mono',monospace;font-size:0.72rem;letter-spacing:0.18em;
                  text-transform:uppercase;color:#9399b8;margin-bottom:1rem;">
        {'Custom JD Mode' if use_custom_jd else 'Ready for Analysis'}
      </div>
      <div style="font-family:'DM Mono',monospace;font-size:0.67rem;color:#c5cbe8;
                  max-width:420px;margin:0 auto;line-height:1.9;">
        {mode_hint}
      </div>
    </div>
    """, unsafe_allow_html=True)
