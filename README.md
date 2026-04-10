# CRAG Career Advisor — Streamlit Application

**Corrective Retrieval-Augmented Generation (CRAG)** AI-powered career advisor built as a modern minimalist Streamlit web application. This project extends the Phase 4 CRAG notebook into a fully interactive, deployable web app.

---

## Features

- **Resume Analysis** — Paste any resume text and get an instant AI-powered career path recommendation
- **CRAG Pipeline** — Full 6-step CRAG pipeline: SBERT retrieval → relevance grading → corrective retrieval → knowledge refinement → skill-gap analysis → ATS optimization
- **Three Retrieval Modes** — SBERT Direct (CORRECT), Ensemble SBERT+TF-IDF (AMBIGUOUS), TF-IDF Corrective (INCORRECT)
- **Skill Gap Analysis** — Visual breakdown of transferable skills vs. missing upskilling targets
- **ATS Score Gauge** — Before/after ATS optimization score with keyword injection
- **Interactive Charts** — Top job matches bar chart, skill radar chart, skill gap overview
- **24 Industry Categories** — IT, Finance, HR, Healthcare, Engineering, Law, Design, and more
- **Quick Examples** — One-click sample resumes for Software Engineer, Financial Analyst, HR Manager

---

## Project Structure

```
crag_advisor/
├── app.py           # Main Streamlit application (UI + rendering)
├── crag_engine.py   # Core CRAG engine (SBERT, TF-IDF, pipeline logic)
├── requirements.txt # Python dependencies
├── test_engine.py   # Engine validation test
└── README.md        # This file
```

---

## Installation & Running

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## CRAG Pipeline Steps

| Step | Name | Description |
|------|------|-------------|
| 1 | SBERT Retrieval | Semantic embedding similarity against 24 job profiles |
| 2 | Relevance Grading | CORRECT (≥0.55) / AMBIGUOUS (0.30–0.55) / INCORRECT (<0.30) |
| 3 | Corrective Retrieval | SBERT direct, TF-IDF fallback, or 70/30 ensemble |
| 4 | Knowledge Refinement | Filter JD skills by resume semantic relevance (threshold 0.20) |
| 5 | Skill-Gap Analysis | Transferable skills vs. missing upskilling targets |
| 6 | ATS Optimization | Synonym mapping + keyword injection to improve ATS score |

---

## Grading Thresholds

| Grade | Condition | Action |
|-------|-----------|--------|
| **CORRECT** | sim ≥ 0.55 | Use SBERT retrieval directly |
| **AMBIGUOUS** | 0.30 ≤ sim < 0.55 | Ensemble: 70% SBERT + 30% TF-IDF |
| **INCORRECT** | sim < 0.30 | Discard SBERT → TF-IDF corrective retrieval |

---

## Tech Stack

- **Streamlit** — Web framework
- **Sentence Transformers** — SBERT (`all-MiniLM-L6-v2`) for semantic embeddings
- **scikit-learn** — TF-IDF vectorizer and cosine similarity
- **Plotly** — Interactive charts (bar, radar, gauge)
- **NumPy / Pandas** — Data processing

---

## References

- Yan, S., Gu, J., Zhu, Y., & Ling, Z. (2024). **Corrective Retrieval Augmented Generation**. arXiv:2401.15884.
- Reimers, N., & Gurevych, I. (2019). **Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks**. EMNLP.
- O\*NET Resource Center. U.S. Department of Labor. https://www.onetcenter.org
