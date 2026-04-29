"""
app.py — CRAG Career Advisor
Editorial-grade Streamlit application.
Resume × Job Description → Match Score + Skill Gap + ATS Report
"""

import io
import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from crag_engine import CRAGEngine

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CRAG Career Advisor",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=IBM+Plex+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

/* ─ Reset ─ */
*, *::before, *::after { box-sizing: border-box; margin: 0; }

:root {
  --bg:       #F7F6F2;
  --surface:  #FFFFFF;
  --ink:      #1A1C27;
  --ink-2:    #5A5D72;
  --ink-3:    #A8ABBE;
  --coral:    #E8501A;
  --blue:     #2352E8;
  --green:    #1A7A4A;
  --amber:    #C47B00;
  --red:      #C0281A;
  --border:   #E6E4DC;
  --shadow:   0 2px 16px rgba(26,28,39,0.08);
  --shadow-lg:0 8px 40px rgba(26,28,39,0.13);
}

html, body, [data-testid="stApp"] {
  background: var(--bg) !important;
  color: var(--ink) !important;
  font-family: 'Plus Jakarta Sans', sans-serif !important;
}

/* Hide chrome */
#MainMenu, footer, header, [data-testid="stToolbar"] { display:none !important; }

/* Scrollbar */
::-webkit-scrollbar { width:4px; }
::-webkit-scrollbar-thumb { background:#D8D6CE; border-radius:2px; }

/* Main container */
.block-container {
  padding: 0 2.5rem 4rem !important;
  max-width: 1300px !important;
}

/* ─ Sidebar ─ */
[data-testid="stSidebar"] {
  background: var(--ink) !important;
  border-right: none !important;
}
[data-testid="stSidebar"] > div:first-child { padding: 2rem 1.5rem !important; }
[data-testid="stSidebar"] * { color: #E8E7F0 !important; }
[data-testid="stSidebar"] .stButton > button {
  background: rgba(255,255,255,0.08) !important;
  border: 1px solid rgba(255,255,255,0.15) !important;
  color: #E8E7F0 !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.72rem !important;
  width: 100% !important;
  border-radius: 6px !important;
  padding: 0.5rem 0.75rem !important;
  transition: all 0.18s !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
  background: var(--coral) !important;
  border-color: var(--coral) !important;
  color: #fff !important;
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.1) !important; }

/* ─ Hero ─ */
.hero {
  padding: 3.5rem 0 2.5rem;
  border-bottom: 2px solid var(--ink);
  margin-bottom: 2.5rem;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 2rem;
}
.hero-left h1 {
  font-family: 'Playfair Display', serif !important;
  font-size: 4.2rem !important;
  font-weight: 900 !important;
  line-height: 1.0 !important;
  letter-spacing: -0.03em !important;
  color: var(--ink) !important;
  -webkit-text-fill-color: var(--ink) !important;
}
.hero-left h1 em {
  font-style: italic;
  color: var(--coral);
  -webkit-text-fill-color: var(--coral);
}
.hero-tag {
  display: inline-block;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.65rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--ink-3);
  margin-bottom: 0.75rem;
}
.hero-right {
  text-align: right;
  padding-bottom: 0.5rem;
}
.hero-right p {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.7rem;
  color: var(--ink-3);
  line-height: 1.8;
}
.status-dot {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.68rem;
  color: var(--green);
  background: #E8F5EE;
  border: 1px solid #A8D9BC;
  border-radius: 20px;
  padding: 0.3rem 0.75rem;
  margin-bottom: 0.6rem;
}
.status-dot::before {
  content: '';
  width: 7px; height: 7px;
  border-radius: 50%;
  background: var(--green);
  display: inline-block;
}

/* ─ Section label ─ */
.section-label {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.62rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--ink-3);
  margin-bottom: 0.6rem;
}

/* ─ Upload cards ─ */
.upload-card {
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: 16px;
  padding: 1.75rem 1.75rem 1rem;
  box-shadow: var(--shadow);
  transition: border-color 0.2s, box-shadow 0.2s;
  height: 100%;
}
.upload-card:hover {
  border-color: var(--ink-3);
  box-shadow: var(--shadow-lg);
}
.upload-card-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border);
}
.upload-card-icon {
  width: 40px; height: 40px;
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.1rem;
  flex-shrink: 0;
}
.icon-resume  { background: #EEF2FF; }
.icon-jd      { background: #FFF3EE; }
.upload-card-title {
  font-family: 'Playfair Display', serif;
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.2;
}
.upload-card-sub {
  font-size: 0.72rem;
  color: var(--ink-3);
  font-family: 'IBM Plex Mono', monospace;
  margin-top: 0.1rem;
}

/* ─ File uploader overrides ─ */
[data-testid="stFileUploader"] {
  background: var(--bg) !important;
  border: 2px dashed var(--border) !important;
  border-radius: 12px !important;
  transition: border-color 0.2s !important;
}
[data-testid="stFileUploader"]:hover {
  border-color: var(--coral) !important;
}
[data-testid="stFileUploadDropzone"] { background: transparent !important; border: none !important; }
[data-testid="stFileUploadDropzone"] p { font-family: 'IBM Plex Mono', monospace !important; font-size: 0.75rem !important; color: var(--ink-3) !important; }

/* ─ Text area ─ */
.stTextArea textarea {
  background: var(--bg) !important;
  border: 1.5px solid var(--border) !important;
  border-radius: 10px !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.76rem !important;
  color: var(--ink) !important;
  line-height: 1.7 !important;
  padding: 0.9rem !important;
}
.stTextArea textarea:focus {
  border-color: var(--blue) !important;
  box-shadow: 0 0 0 3px rgba(35,82,232,0.08) !important;
}
.stTextArea textarea::placeholder { color: var(--ink-3) !important; }

/* ─ Selectbox ─ */
[data-testid="stSelectbox"] > div > div {
  background: var(--bg) !important;
  border: 1.5px solid var(--border) !important;
  border-radius: 8px !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.76rem !important;
  color: var(--ink) !important;
}

/* ─ Match button ─ */
.match-btn-wrap .stButton > button {
  background: var(--ink) !important;
  color: #FFFFFF !important;
  border: none !important;
  border-radius: 12px !important;
  font-family: 'Playfair Display', serif !important;
  font-size: 1.1rem !important;
  font-weight: 700 !important;
  letter-spacing: 0.01em !important;
  padding: 1rem 2.5rem !important;
  width: 100% !important;
  transition: all 0.2s !important;
  box-shadow: 0 4px 20px rgba(26,28,39,0.25) !important;
}
.match-btn-wrap .stButton > button:hover {
  background: var(--coral) !important;
  box-shadow: 0 8px 30px rgba(232,80,26,0.35) !important;
  transform: translateY(-1px) !important;
}

/* ─ Results header ─ */
.results-header {
  margin: 2.5rem 0 2rem;
  padding: 2rem 2rem 1.5rem;
  background: var(--ink);
  border-radius: 20px;
  color: #FFFFFF;
  position: relative;
  overflow: hidden;
}
.results-header::before {
  content: 'MATCH REPORT';
  position: absolute;
  right: 2rem; top: 50%;
  transform: translateY(-50%);
  font-family: 'Playfair Display', serif;
  font-size: 5rem;
  font-weight: 900;
  opacity: 0.05;
  white-space: nowrap;
  pointer-events: none;
}
.results-title {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.62rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  opacity: 0.5;
  margin-bottom: 0.5rem;
}
.results-score {
  font-family: 'Playfair Display', serif;
  font-size: 3.5rem;
  font-weight: 900;
  line-height: 1;
  color: #FFFFFF;
}
.results-score span {
  font-size: 1.2rem;
  opacity: 0.5;
  font-family: 'IBM Plex Mono', monospace;
  font-weight: 400;
  margin-left: 0.25rem;
}

/* ─ Grade badge ─ */
.grade {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.7rem;
  font-weight: 500;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  padding: 0.3rem 0.8rem;
  border-radius: 20px;
  margin-top: 0.5rem;
}
.grade-CORRECT   { background:#dcfce7; color:#15803d; border:1px solid #86efac; }
.grade-AMBIGUOUS { background:#fef9c3; color:#a16207; border:1px solid #fde047; }
.grade-INCORRECT { background:#fee2e2; color:#b91c1c; border:1px solid #fca5a5; }

/* ─ Metric cards ─ */
.metric-grid {
  display: grid;
  grid-template-columns: repeat(4,1fr);
  gap: 1rem;
  margin: 1.5rem 0;
}
.metric-card {
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: 14px;
  padding: 1.4rem 1.5rem;
  position: relative;
  overflow: hidden;
  box-shadow: var(--shadow);
}
.metric-card::after {
  content: '';
  position: absolute;
  bottom: 0; left: 0; right: 0;
  height: 3px;
  border-radius: 0 0 14px 14px;
}
.mc-coral::after { background: var(--coral); }
.mc-blue::after  { background: var(--blue); }
.mc-green::after { background: var(--green); }
.mc-amber::after { background: var(--amber); }
.metric-label {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.6rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--ink-3);
  margin-bottom: 0.5rem;
}
.metric-value {
  font-family: 'Playfair Display', serif;
  font-size: 2.2rem;
  font-weight: 700;
  color: var(--ink);
  line-height: 1;
}
.metric-sub {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.65rem;
  color: var(--ink-3);
  margin-top: 0.35rem;
}

/* ─ Pills ─ */
.pills { display:flex; flex-wrap:wrap; gap:0.4rem; margin-top:0.6rem; }
.pill {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.67rem;
  padding: 0.28rem 0.65rem;
  border-radius: 5px;
  letter-spacing: 0.03em;
}
.pill-have  { background:#EEF2FF; color:#3B4FCC; border:1px solid #C3CCFA; }
.pill-gap   { background:#FFF3EE; color:var(--coral); border:1px solid #FAC3AD; }
.pill-added { background:#EDFAF3; color:var(--green); border:1px solid #A3DFB8; }

/* ─ ATS bar ─ */
.ats-track { background:#F0EEE8; height:8px; border-radius:4px; overflow:hidden; margin:0.4rem 0 0.2rem; }
.ats-fill  { height:100%; border-radius:4px; transition:width 0.6s ease; }

/* ─ Panel headers ─ */
.panel-head {
  display: flex; align-items: center; gap: 0.6rem;
  margin: 2rem 0 1rem;
}
.panel-head-line { flex:1; height:1px; background:var(--border); }
.panel-head-text {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.62rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--ink-3);
  white-space: nowrap;
}

/* ─ Info box ─ */
.info-box {
  background: #F0EEE8;
  border-left: 3px solid var(--ink);
  border-radius: 0 8px 8px 0;
  padding: 0.85rem 1rem;
  font-size: 0.78rem;
  color: var(--ink-2);
  line-height: 1.65;
}
.info-box strong { color: var(--ink); font-weight: 600; }

/* ─ Tabs ─ */
[data-testid="stTabs"] [role="tablist"] {
  border-bottom: 2px solid var(--border) !important;
  gap: 0 !important;
}
[data-testid="stTabs"] [role="tab"] {
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.68rem !important;
  letter-spacing: 0.1em !important;
  text-transform: uppercase !important;
  color: var(--ink-3) !important;
  padding: 0.65rem 1.25rem !important;
  border: none !important;
  transition: color 0.18s !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  color: var(--ink) !important;
  border-bottom: 2px solid var(--coral) !important;
  background: transparent !important;
}

/* ─ Spinner / progress ─ */
.stProgress > div > div { background: var(--coral) !important; }
.stSpinner > div { border-top-color: var(--coral) !important; }

/* ─ Sidebar stats ─ */
.sb-stat { display:flex; justify-content:space-between; padding:0.4rem 0; border-bottom:1px solid rgba(255,255,255,0.07); }
.sb-label { font-family:'IBM Plex Mono',monospace; font-size:0.68rem; opacity:0.5; }
.sb-val   { font-family:'IBM Plex Mono',monospace; font-size:0.68rem; color:#E8501A !important; }

/* General buttons */
.stButton > button {
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  border-radius: 8px !important;
  transition: all 0.18s !important;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ────────────────────────────────────────────────────────────────────
def extract_text(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    raw  = uploaded_file.read()
    if name.endswith(".txt"):
        return raw.decode("utf-8", errors="ignore")
    elif name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join(p.extract_text() or "" for p in reader.pages)
        except ImportError:
            st.error("pypdf not installed. Run: pip install pypdf")
            return ""
    elif name.endswith(".docx"):
        try:
            from docx import Document
            return "\n".join(p.text for p in Document(io.BytesIO(raw)).paragraphs)
        except ImportError:
            st.error("python-docx not installed. Run: pip install python-docx")
            return ""
    st.error("Unsupported format. Use PDF, DOCX, or TXT.")
    return ""


# ── Engine ─────────────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def get_engine():
    e = CRAGEngine()
    e.load()
    return e


# ── Plotly theme ───────────────────────────────────────────────────────────────
PL = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="IBM Plex Mono, monospace", color="#A8ABBE", size=11),
    margin=dict(l=0, r=0, t=10, b=0),
)

def chart_donut(pct):
    fig = go.Figure(go.Pie(
        values=[pct, 100-pct], labels=["Match","Gap"], hole=0.74,
        marker=dict(colors=["#1A1C27","#F0EEE8"], line=dict(width=0)),
        textinfo="none",
        hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
    ))
    fig.add_annotation(text=f"<b>{pct:.0f}%</b>", x=0.5, y=0.55,
        font=dict(size=28, color="#1A1C27", family="Playfair Display, serif"), showarrow=False)
    fig.add_annotation(text="skill match", x=0.5, y=0.36,
        font=dict(size=10, color="#A8ABBE", family="IBM Plex Mono, monospace"), showarrow=False)
    fig.update_layout(**PL, showlegend=False, height=200)
    return fig

def chart_ats(before, after):
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=after*100,
        delta=dict(reference=before*100, increasing=dict(color="#1A7A4A"),
                   decreasing=dict(color="#C0281A"), valueformat=".1f", suffix="%"),
        number=dict(suffix="%", font=dict(size=32, color="#1A1C27", family="Playfair Display, serif")),
        gauge=dict(
            axis=dict(range=[0,100], tickwidth=0, tickfont=dict(size=9, color="#D8D6CE")),
            bar=dict(color="#E8501A", thickness=0.22),
            bgcolor="#F7F6F2", borderwidth=0,
            steps=[dict(range=[0,40],color="#F0EEE8"),dict(range=[40,70],color="#EAE8E0"),dict(range=[70,100],color="#E4E2D8")],
            threshold=dict(line=dict(color="#2352E8",width=2), thickness=0.75, value=before*100),
        ),
    ))
    fig.update_layout(**PL, showlegend=False, height=220)
    return fig

def chart_scores(sbert, tfidf, ensemble):
    fig = go.Figure()
    for label, val, color in [
        ("SBERT Semantic", sbert,    "#2352E8"),
        ("TF-IDF Keyword", tfidf,    "#A8ABBE"),
        ("Ensemble Score", ensemble, "#E8501A"),
    ]:
        fig.add_trace(go.Bar(
            x=[val], y=[label], orientation="h",
            marker=dict(color=color, line=dict(width=0)),
            text=[f"{val:.3f}"], textposition="outside",
            textfont=dict(size=10, color="#5A5D72"),
            hovertemplate=f"{label}: %{{x:.4f}}<extra></extra>",
        ))
    fig.update_layout(
        **PL, showlegend=False, height=160, barmode="overlay",
        xaxis=dict(range=[0,1.2], showgrid=True, gridcolor="#F0EEE8", zeroline=False,
                   tickfont=dict(size=9, color="#D8D6CE")),
        yaxis=dict(showgrid=False, tickfont=dict(size=10, color="#5A5D72")),
        bargap=0.35,
    )
    return fig


# ── Sidebar ────────────────────────────────────────────────────────────────────
SAMPLES = {
    "💻 Software Engineer": """John Doe | john@email.com | github.com/johndoe
Experienced software engineer with 5 years developing scalable web applications.
Proficient in Python, JavaScript, React, and REST APIs. Strong background in AWS,
Docker, and Kubernetes for cloud deployments. Familiar with SQL databases, MongoDB,
and data analysis using pandas. Worked in agile scrum teams with CI/CD pipelines
using Git and DevOps practices. Machine learning model deployment and NLP pipelines
using TensorFlow and PyTorch.""",

    "📊 Financial Analyst": """Sarah Chen | CFA Level II Candidate
4 years in equity research and financial modeling. Expertise in DCF valuation,
financial statement analysis, and portfolio management. Advanced Excel, Bloomberg
Terminal, SQL, Python for data analysis. Financial reporting (GAAP/IFRS), risk
management, investment research, budgeting, forecasting, auditing, taxation.""",

    "🧑‍💼 HR Manager": """Priya Sharma | SHRM-CP Certified
6 years HR experience. Talent acquisition, onboarding, performance management,
HRIS (SAP, Workday), payroll, employee relations, labor law compliance, training,
compensation & benefits, succession planning, diversity & inclusion. Excel, SQL.""",
}

SAMPLE_JDS = {
    "🖥️ Senior Python Developer": """We seek a Senior Python Developer with 5+ years of experience.
Required: Python, REST APIs, SQL, AWS or Azure, Docker, Kubernetes, Git.
Strong knowledge of machine learning, data analysis, and DevOps practices.
Experience with React or JavaScript front-end development is a plus.
Agile/scrum team environment. Deep Learning or NLP experience preferred.""",

    "💰 Finance Manager": """Finance Manager required with CFA or equivalent qualification.
Skills: financial modeling, DCF, Excel, Bloomberg, GAAP/IFRS compliance,
risk management, portfolio management, budgeting and forecasting, SQL,
financial reporting, auditing. 5+ years in investment or corporate finance.""",
}

with st.sidebar:
    st.markdown("""
    <div style="font-family:'Playfair Display',serif;font-size:1.35rem;font-weight:700;
                color:#FFFFFF;margin-bottom:0.2rem;">◆ CRAG Advisor</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;
                opacity:0.35;letter-spacing:0.14em;text-transform:uppercase;
                margin-bottom:2rem;">Career Intelligence Engine</div>
    """, unsafe_allow_html=True)

    with st.spinner("Loading engine…"):
        engine = get_engine()

    st.markdown("""
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;opacity:0.35;
                letter-spacing:0.18em;text-transform:uppercase;margin-bottom:0.6rem;">
        Engine Status
    </div>""", unsafe_allow_html=True)
    for k, v in [("SBERT","✓ Ready"),("TF-IDF","✓ Fitted"),("Industries","24"),("Skills","200+")]:
        st.markdown(f'<div class="sb-stat"><span class="sb-label">{k}</span><span class="sb-val">{v}</span></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;opacity:0.35;
                letter-spacing:0.18em;text-transform:uppercase;margin-bottom:0.6rem;">
        Sample Resumes
    </div>""", unsafe_allow_html=True)
    for label, text in SAMPLES.items():
        if st.button(label, key=f"sr_{label}"):
            st.session_state["resume_text"] = text.strip()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;opacity:0.35;
                letter-spacing:0.18em;text-transform:uppercase;margin-bottom:0.6rem;">
        Sample Job Descriptions
    </div>""", unsafe_allow_html=True)
    for label, text in SAMPLE_JDS.items():
        if st.button(label, key=f"sj_{label}"):
            st.session_state["jd_text"] = text.strip()


# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-left">
    <div class="hero-tag">AI-Powered Career Matching</div>
    <h1>Resume <em>×</em><br>Job Match</h1>
  </div>
  <div class="hero-right">
    <div class="status-dot">Engine Active</div>
    <p>SBERT Semantic Similarity<br>TF-IDF Keyword Analysis<br>CRAG Corrective Retrieval<br>ATS Optimization</p>
  </div>
</div>
""", unsafe_allow_html=True)


# ── Upload cards ───────────────────────────────────────────────────────────────
col_r, col_j = st.columns(2, gap="large")

# ── Resume card ────────────────────────────────────────────────────────────────
with col_r:
    st.markdown("""
    <div class="upload-card">
      <div class="upload-card-header">
        <div class="upload-card-icon icon-resume">📄</div>
        <div>
          <div class="upload-card-title">Your Resume</div>
          <div class="upload-card-sub">Upload PDF, DOCX, or TXT — or paste below</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    resume_method = st.selectbox(
        "Resume input",
        ["📁  Upload a file (PDF, DOCX, TXT)", "✏️  Paste resume text"],
        key="resume_method", label_visibility="collapsed",
    )

    resume_text = ""
    if "Upload" in resume_method:
        uf = st.file_uploader("Resume", type=["pdf","docx","txt"],
                              key="resume_file", label_visibility="collapsed")
        if uf:
            with st.spinner("Extracting text…"):
                extracted = extract_text(uf)
            if extracted.strip():
                st.session_state["resume_text"] = extracted
                st.success(f"✓ {len(extracted.split())} words from **{uf.name}**")
        resume_text = st.session_state.get("resume_text", "")
    else:
        resume_text = st.text_area(
            "Resume text", height=220,
            value=st.session_state.get("resume_text",""),
            placeholder="Paste your full resume here — skills, experience, education, certifications…",
            key="resume_paste", label_visibility="collapsed",
        )
        if resume_text:
            st.session_state["resume_text"] = resume_text

    if resume_text:
        wc = len(resume_text.split())
        st.markdown(f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.65rem;'
                    f'color:{"#1A7A4A" if wc>30 else "#A8ABBE"};margin-top:0.4rem;">'
                    f'{"✓" if wc>30 else "○"} {wc} words detected</div>',
                    unsafe_allow_html=True)

# ── JD card ────────────────────────────────────────────────────────────────────
with col_j:
    st.markdown("""
    <div class="upload-card">
      <div class="upload-card-header">
        <div class="upload-card-icon icon-jd">📋</div>
        <div>
          <div class="upload-card-title">Job Description</div>
          <div class="upload-card-sub">Upload PDF, DOCX, or TXT — or paste below</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    jd_method = st.selectbox(
        "JD input",
        ["📁  Upload a file (PDF, DOCX, TXT)", "✏️  Paste job description text"],
        key="jd_method", label_visibility="collapsed",
    )

    jd_text = ""
    if "Upload" in jd_method:
        uf_jd = st.file_uploader("Job Description", type=["pdf","docx","txt"],
                                 key="jd_file", label_visibility="collapsed")
        if uf_jd:
            with st.spinner("Extracting text…"):
                jd_extracted = extract_text(uf_jd)
            if jd_extracted.strip():
                st.session_state["jd_text"] = jd_extracted
                st.success(f"✓ {len(jd_extracted.split())} words from **{uf_jd.name}**")
        jd_text = st.session_state.get("jd_text", "")
    else:
        jd_text = st.text_area(
            "JD text", height=220,
            value=st.session_state.get("jd_text",""),
            placeholder="Paste the job description here — role, responsibilities, required skills, qualifications…",
            key="jd_paste", label_visibility="collapsed",
        )
        if jd_text:
            st.session_state["jd_text"] = jd_text

    if jd_text:
        wc = len(jd_text.split())
        st.markdown(f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.65rem;'
                    f'color:{"#1A7A4A" if wc>10 else "#A8ABBE"};margin-top:0.4rem;">'
                    f'{"✓" if wc>10 else "○"} {wc} words detected</div>',
                    unsafe_allow_html=True)


# ── Match button ───────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
b1, b2, b3 = st.columns([3, 2, 3])
with b2:
    r_ok = resume_text.strip() and len(resume_text.split()) > 10
    j_ok = jd_text.strip()     and len(jd_text.split()) > 5
    ready = r_ok and j_ok

    st.markdown('<div class="match-btn-wrap">', unsafe_allow_html=True)
    clicked = st.button(
        "◆  Match Now" if ready else "◆  Add Both Files First",
        use_container_width=True, key="match_btn",
    )
    st.markdown('</div>', unsafe_allow_html=True)

    if not ready and clicked:
        if not r_ok: st.warning("Please add your resume.", icon="⚠️")
        if not j_ok: st.warning("Please add a job description.", icon="⚠️")

if clicked and ready:
    with st.spinner("Running CRAG pipeline…"):
        result = engine.analyze_against_jd(resume_text, jd_text)
    st.session_state["result"] = result

result = st.session_state.get("result")


# ── Results ────────────────────────────────────────────────────────────────────
if result:
    grade      = result["crag_grade"]
    sbert      = result["sbert_score"]
    tfidf      = result["tfidf_score"]
    ensemble   = result["ensemble_score"]
    match_pct  = result["match_pct"]
    gap_size   = result["gap_size"]
    ats_before = result["ats_before"]
    ats_after  = result["ats_after"]
    ats_delta  = result["ats_delta"]
    closest    = result["closest_category"].replace("-"," ").title()

    # ── Results header banner ──────────────────────────────────────────────────
    mp_color = "#1A7A4A" if match_pct>=60 else "#C47B00" if match_pct>=35 else "#C0281A"
    st.markdown(f"""
    <div class="results-header">
      <div class="results-title">Match Analysis Complete</div>
      <div style="display:flex;align-items:flex-end;gap:2.5rem;flex-wrap:wrap;">
        <div>
          <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;
                      opacity:0.45;letter-spacing:0.14em;margin-bottom:0.3rem;">
            ENSEMBLE SCORE
          </div>
          <div class="results-score">{ensemble:.2f}<span>/ 1.00</span></div>
        </div>
        <div>
          <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;
                      opacity:0.45;letter-spacing:0.14em;margin-bottom:0.3rem;">
            SKILL MATCH
          </div>
          <div class="results-score" style="color:{'#7AFFA8' if match_pct>=60 else '#FFD97A' if match_pct>=35 else '#FF9A9A'};">
            {match_pct:.0f}<span>%</span>
          </div>
        </div>
        <div>
          <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;
                      opacity:0.45;letter-spacing:0.14em;margin-bottom:0.3rem;">
            CRAG GRADE
          </div>
          <div class="grade grade-{grade}" style="margin-top:0.1rem;">{grade}</div>
        </div>
        <div style="margin-left:auto;text-align:right;opacity:0.4;">
          <div style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;">
            Nearest industry<br><strong style="opacity:1;color:#fff;">{closest}</strong>
          </div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Metric cards ───────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="metric-grid">
      <div class="metric-card mc-coral">
        <div class="metric-label">SBERT Semantic</div>
        <div class="metric-value">{sbert:.3f}</div>
        <div class="metric-sub">deep semantic similarity</div>
      </div>
      <div class="metric-card mc-blue">
        <div class="metric-label">TF-IDF Keyword</div>
        <div class="metric-value">{tfidf:.3f}</div>
        <div class="metric-sub">keyword overlap score</div>
      </div>
      <div class="metric-card mc-green">
        <div class="metric-label">ATS Improvement</div>
        <div class="metric-value">+{ats_delta:.3f}</div>
        <div class="metric-sub">{ats_before:.3f} → {ats_after:.3f}</div>
      </div>
      <div class="metric-card mc-amber">
        <div class="metric-label">Skill Gaps</div>
        <div class="metric-value">{gap_size}</div>
        <div class="metric-sub">{len(result['transferable'])} skills matched</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tabs ───────────────────────────────────────────────────────────────────
    tab1, tab2, tab3 = st.tabs([
        "◆  Skills Breakdown",
        "◇  Score Analysis",
        "◈  ATS Report",
    ])

    # ── Tab 1: Skills ──────────────────────────────────────────────────────────
    with tab1:
        c1, c2, c3 = st.columns([2, 2, 1], gap="large")

        with c1:
            st.markdown('<div class="panel-head"><span class="panel-head-text">Skills You Have</span><div class="panel-head-line"></div></div>', unsafe_allow_html=True)
            if result["transferable"]:
                pills = "".join(f'<span class="pill pill-have">{s}</span>' for s in result["transferable"])
                st.markdown(f'<div class="pills">{pills}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="info-box">No matching skills found between your resume and this JD.</div>', unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="panel-head"><span class="panel-head-text">Skills to Acquire</span><div class="panel-head-line"></div></div>', unsafe_allow_html=True)
            if result["skill_gap"]:
                pills = "".join(f'<span class="pill pill-gap">{s}</span>' for s in result["skill_gap"])
                st.markdown(f'<div class="pills">{pills}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="info-box" style="border-left-color:#1A7A4A;">🎉 No skill gaps — perfect match!</div>', unsafe_allow_html=True)

        with c3:
            st.markdown('<div class="panel-head"><span class="panel-head-text">Coverage</span><div class="panel-head-line"></div></div>', unsafe_allow_html=True)
            st.plotly_chart(chart_donut(match_pct), use_container_width=True, config={"displayModeBar":False})

        # JD skills
        if result.get("jd_skills"):
            st.markdown('<div class="panel-head"><span class="panel-head-text">All Skills Found in JD</span><div class="panel-head-line"></div></div>', unsafe_allow_html=True)
            pills = "".join(f'<span class="pill pill-have">{s}</span>' for s in result["jd_skills"])
            st.markdown(f'<div class="pills">{pills}</div>', unsafe_allow_html=True)

    # ── Tab 2: Scores ──────────────────────────────────────────────────────────
    with tab2:
        c4, c5 = st.columns([3, 2], gap="large")
        with c4:
            st.markdown('<div class="panel-head"><span class="panel-head-text">Score Comparison</span><div class="panel-head-line"></div></div>', unsafe_allow_html=True)
            st.plotly_chart(chart_scores(sbert, tfidf, ensemble), use_container_width=True, config={"displayModeBar":False})

            st.markdown(f"""
            <div class="info-box" style="margin-top:1rem;">
                <strong>SBERT ({sbert:.4f})</strong> — deep semantic understanding of meaning and context.<br>
                <strong>TF-IDF ({tfidf:.4f})</strong> — exact keyword and phrase overlap.<br>
                <strong>Ensemble ({ensemble:.4f})</strong> — weighted combination (70% SBERT + 30% TF-IDF).<br><br>
                CRAG Grade: <strong>{grade}</strong> — {
                    "high confidence match." if grade=="CORRECT"
                    else "moderate confidence — review gaps carefully." if grade=="AMBIGUOUS"
                    else "low confidence — significant mismatch detected."
                }
            </div>
            """, unsafe_allow_html=True)

        with c5:
            st.markdown('<div class="panel-head"><span class="panel-head-text">What the Scores Mean</span><div class="panel-head-line"></div></div>', unsafe_allow_html=True)
            for rng, label, color in [
                ("0.7 – 1.0", "Strong Match", "#1A7A4A"),
                ("0.5 – 0.7", "Good Match",   "#2352E8"),
                ("0.3 – 0.5", "Partial Match","#C47B00"),
                ("0.0 – 0.3", "Weak Match",   "#C0281A"),
            ]:
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:0.75rem;
                            padding:0.5rem 0;border-bottom:1px solid #F0EEE8;">
                  <div style="width:10px;height:10px;border-radius:50%;
                              background:{color};flex-shrink:0;"></div>
                  <div style="font-family:'IBM Plex Mono',monospace;font-size:0.68rem;color:#5A5D72;">
                    {rng}</div>
                  <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:0.75rem;
                              font-weight:600;color:#1A1C27;">{label}</div>
                </div>
                """, unsafe_allow_html=True)

            # Word counts
            st.markdown(f"""
            <div style="margin-top:1rem;padding:0.85rem;background:#F7F6F2;border-radius:8px;">
              <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;
                          opacity:0.5;letter-spacing:0.14em;text-transform:uppercase;
                          margin-bottom:0.5rem;">Document Info</div>
              <div style="font-family:'IBM Plex Mono',monospace;font-size:0.7rem;color:#5A5D72;line-height:1.8;">
                Resume: {result['word_count_resume']} words<br>
                JD: {result['word_count_jd']} words
              </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Tab 3: ATS ─────────────────────────────────────────────────────────────
    with tab3:
        c6, c7 = st.columns([2, 3], gap="large")
        with c6:
            st.markdown('<div class="panel-head"><span class="panel-head-text">ATS Score</span><div class="panel-head-line"></div></div>', unsafe_allow_html=True)
            st.plotly_chart(chart_ats(ats_before, ats_after), use_container_width=True, config={"displayModeBar":False})

            for lbl, val, col in [("Before optimisation", ats_before,"#D8D6CE"),("After optimisation", ats_after,"#E8501A")]:
                st.markdown(f"""
                <div style="margin-bottom:0.65rem;">
                  <div style="display:flex;justify-content:space-between;margin-bottom:3px;">
                    <span style="font-family:'IBM Plex Mono',monospace;font-size:0.68rem;color:#A8ABBE;">{lbl}</span>
                    <span style="font-family:'IBM Plex Mono',monospace;font-size:0.68rem;color:#5A5D72;">{val:.4f}</span>
                  </div>
                  <div class="ats-track"><div class="ats-fill" style="width:{val*100:.1f}%;background:{col};"></div></div>
                </div>""", unsafe_allow_html=True)

            dc = "#1A7A4A" if ats_delta>=0 else "#C0281A"
            st.markdown(f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.72rem;'
                        f'color:{dc};text-align:center;margin-top:0.75rem;font-weight:500;">'
                        f'{"▲" if ats_delta>=0 else "▼"} {abs(ats_delta):.4f} ATS improvement</div>',
                        unsafe_allow_html=True)

        with c7:
            st.markdown('<div class="panel-head"><span class="panel-head-text">Keywords Added to Resume</span><div class="panel-head-line"></div></div>', unsafe_allow_html=True)
            if result["ats_terms_added"]:
                pills = "".join(f'<span class="pill pill-added">{t}</span>' for t in result["ats_terms_added"])
                st.markdown(f'<div class="pills">{pills}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="info-box" style="border-left-color:#1A7A4A;">Your resume already contains all relevant JD keywords.</div>', unsafe_allow_html=True)

            st.markdown("""
            <div class="info-box" style="margin-top:1.25rem;">
                <strong>How ATS optimisation works:</strong><br><br>
                1. Missing keywords from the JD are identified<br>
                2. They are injected into a copy of your resume<br>
                3. TF-IDF similarity is re-measured against the JD<br>
                4. The delta shows how much your ATS score improves<br><br>
                A higher ATS score means your resume is more likely to
                pass automated screening filters used by recruiters.
            </div>
            """, unsafe_allow_html=True)

# ── Empty state ────────────────────────────────────────────────────────────────
else:
    st.markdown("""
    <div style="text-align:center;padding:5rem 2rem;">
      <div style="font-family:'Playfair Display',serif;font-size:5rem;
                  color:#E6E4DC;font-weight:900;margin-bottom:1rem;">◆</div>
      <div style="font-family:'IBM Plex Mono',monospace;font-size:0.72rem;
                  letter-spacing:0.2em;text-transform:uppercase;color:#A8ABBE;
                  margin-bottom:0.75rem;">Ready to Match</div>
      <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:0.85rem;
                  color:#A8ABBE;max-width:340px;margin:0 auto;line-height:1.8;">
        Upload your <strong style="color:#1A1C27;">resume</strong> and a
        <strong style="color:#1A1C27;">job description</strong> above,
        then click <strong style="color:#E8501A;">Match Now</strong> to see
        your full compatibility report.
      </div>
    </div>
    """, unsafe_allow_html=True)
