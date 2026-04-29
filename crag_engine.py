"""
crag_engine.py
Core CRAG (Corrective Retrieval-Augmented Generation) engine
for the AI Career Advisor application.
"""

import re
import warnings
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer

warnings.filterwarnings("ignore")

# ── Thresholds ────────────────────────────────────────────────────────────────
CRAG_CORRECT_THRESHOLD   = 0.55
CRAG_INCORRECT_THRESHOLD = 0.30
SBERT_WEIGHT             = 0.70
TFIDF_WEIGHT             = 0.30
REFINEMENT_THRESHOLD     = 0.20

# ── Skill Vocabulary (24 industries) ─────────────────────────────────────────
SKILL_VOCAB = {
    "INFORMATION-TECHNOLOGY": [
        "python","java","sql","c++","javascript","html","css","react",
        "aws","azure","gcp","docker","kubernetes","git","linux","api","rest",
        "machine learning","deep learning","nlp","data analysis","cloud",
        "agile","scrum","devops","network","security","database","mongodb",
        "tensorflow","pytorch","spark","hadoop","tableau","power bi",
    ],
    "ENGINEERING": [
        "autocad","matlab","solidworks","catia","ansys","mechanical","electrical",
        "civil","structural","embedded","plc","quality control","testing",
        "manufacturing","cad","project management","lean","six sigma","iso",
        "welding","hydraulics","pneumatics",
    ],
    "AUTOMOBILE": [
        "autocad","solidworks","matlab","vehicle dynamics","engine","transmission",
        "chassis","powertrain","diagnostics","embedded","can bus","adas",
        "electric vehicle","hvac","quality","manufacturing",
    ],
    "CONSTRUCTION": [
        "autocad","revit","project management","budgeting","scheduling","structural",
        "civil","surveying","cad","safety","osha","estimating","procurement",
        "contract","site management","bim",
    ],
    "BUSINESS-DEVELOPMENT": [
        "sales","crm","negotiation","lead generation","market research",
        "strategic planning","business analysis","forecasting","kpi","partnership",
        "pitching","client acquisition","revenue growth","salesforce","excel",
        "presentation","networking",
    ],
    "FINANCE": [
        "financial analysis","excel","accounting","financial modeling","budgeting",
        "forecasting","valuation","dcf","sql","python","bloomberg","risk management",
        "portfolio","investment","cfa","financial reporting","auditing","taxation",
        "ifrs","gaap",
    ],
    "ACCOUNTANT": [
        "accounting","gaap","ifrs","tally","quickbooks","excel","auditing",
        "taxation","financial reporting","accounts payable","accounts receivable",
        "reconciliation","budgeting","payroll","sap","balance sheet",
    ],
    "BANKING": [
        "risk management","credit analysis","financial modeling","excel","aml","kyc",
        "compliance","investment","portfolio","lending","retail banking",
        "corporate banking","treasury","bloomberg","cfa","loan processing",
        "financial analysis","regulatory","fraud detection",
    ],
    "CONSULTANT": [
        "business analysis","strategic planning","project management",
        "stakeholder management","excel","powerpoint","data analysis",
        "change management","process improvement","six sigma","lean","erp",
        "sap","crm","communication","presentation",
    ],
    "SALES": [
        "sales","crm","negotiation","target","lead generation","cold calling",
        "client relationship","product knowledge","excel","salesforce",
        "presentation","market analysis","b2b","b2c","revenue",
    ],
    "HR": [
        "recruitment","talent acquisition","onboarding","performance management",
        "hris","payroll","employee relations","labor law","training","excel",
        "sap","workday","compensation","benefits","succession planning","diversity",
    ],
    "HEALTHCARE": [
        "patient care","clinical","ehr","hipaa","medical coding","icd-10","cpt",
        "nursing","pharmacology","anatomy","diagnosis","treatment","emr","vitals",
        "medical billing","telemedicine",
    ],
    "TEACHER": [
        "curriculum development","lesson planning","classroom management",
        "assessment","differentiated instruction","lms","student engagement",
        "special education","parent communication","excel","google classroom",
        "stem","literacy",
    ],
    "ADVOCATE": [
        "legal research","case management","litigation","contract drafting",
        "negotiation","courtroom","legal writing","due diligence","compliance",
        "corporate law","criminal law","civil law","client counseling","legal analysis",
    ],
    "CHEF": [
        "food safety","menu planning","culinary arts","food preparation",
        "kitchen management","inventory","cost control","haccp","presentation",
        "pastry","nutrition","food hygiene","catering","recipe development",
    ],
    "FITNESS-TRAINER": [
        "personal training","fitness assessment","nutrition","exercise science",
        "group fitness","cpr","first aid","strength training","cardio","flexibility",
        "client motivation","workout planning","anatomy",
    ],
    "DESIGNER": [
        "photoshop","illustrator","figma","sketch","indesign","ui","ux",
        "typography","branding","wireframing","prototyping","color theory",
        "motion graphics","after effects","user research","accessibility",
    ],
    "AVIATION": [
        "faa regulations","aircraft systems","navigation","flight planning","atc",
        "safety management","maintenance","aviation weather","instrument rating",
        "crew resource management","icao","aerodynamics","emergency procedures",
    ],
    "ARTS": [
        "adobe creative suite","photography","videography","editing","storytelling",
        "social media","content creation","copywriting","branding","illustration",
        "art direction","exhibition","portfolio",
    ],
    "AGRICULTURE": [
        "crop management","irrigation","soil science","pesticides","harvesting",
        "agronomy","livestock","gis","precision agriculture","farm management",
        "supply chain","food safety",
    ],
    "PUBLIC-RELATIONS": [
        "media relations","press release","crisis communication","social media",
        "content creation","brand management","event management","copywriting",
        "stakeholder communication","analytics","seo","influencer marketing",
    ],
    "BPO": [
        "customer service","call center","crm","data entry","communication","excel",
        "quality assurance","escalation management","kpi","helpdesk","ticketing","sla",
    ],
    "APPAREL": [
        "fashion design","garment construction","textile","pattern making","cad",
        "merchandising","trend analysis","retail","supply chain","quality control",
        "illustrator","photoshop","brand management",
    ],
}

ALL_SKILLS = sorted(set(s for skills in SKILL_VOCAB.values() for s in skills))

SYNONYM_MAP = {
    "ml": "machine learning", "ai": "artificial intelligence",
    "js": "javascript", "k8s": "kubernetes", "ci cd": "devops",
    "agile methodology": "agile", "scrum methodology": "scrum",
    "data wrangling": "data analysis", "ms excel": "excel",
    "microsoft excel": "excel", "rdbms": "sql", "mysql": "sql",
    "postgresql": "sql", "financial statements": "financial reporting",
    "balance sheets": "balance sheet", "talent management": "talent acquisition",
    "candidate sourcing": "recruitment", "court appearances": "courtroom",
    "legal briefs": "legal writing", "food hygiene": "food safety",
    "personal fitness": "personal training", "autocad civil": "autocad",
}

# ── JD Templates ──────────────────────────────────────────────────────────────
JD_TEMPLATES = {
    cat: f"{cat.replace('-', ' ').title()} professional with expertise in: {', '.join(skills)}."
    for cat, skills in SKILL_VOCAB.items()
}

df_jd = pd.DataFrame([
    {"category": cat, "jd_text": text}
    for cat, text in JD_TEMPLATES.items()
])

JD_CATS = df_jd["category"].tolist()


# ── Text Utilities ────────────────────────────────────────────────────────────
def clean_text(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", str(text))
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def extract_candidate_skills(text: str, category: str = None) -> list:
    vocab = SKILL_VOCAB.get(category, ALL_SKILLS) if category else ALL_SKILLS
    return [s for s in vocab if s in text]


# ── CRAG Relevance Grader ─────────────────────────────────────────────────────
class CRAGRelevanceGrader:
    def __init__(
        self,
        correct_thresh: float = CRAG_CORRECT_THRESHOLD,
        incorrect_thresh: float = CRAG_INCORRECT_THRESHOLD,
    ):
        self.correct_thresh   = correct_thresh
        self.incorrect_thresh = incorrect_thresh

    def grade(self, sim_score: float) -> str:
        if sim_score >= self.correct_thresh:
            return "CORRECT"
        elif sim_score < self.incorrect_thresh:
            return "INCORRECT"
        else:
            return "AMBIGUOUS"


# ── Corrective Retrieval ──────────────────────────────────────────────────────
def _normalize(arr: np.ndarray) -> np.ndarray:
    lo, hi = arr.min(), arr.max()
    return (arr - lo) / (hi - lo + 1e-9)


def corrective_retrieval(
    sbert_row: np.ndarray,
    tfidf_row: np.ndarray,
    grade: str,
    top_k: int = 5,
) -> tuple:
    if grade == "CORRECT":
        ranked = np.argsort(sbert_row)[::-1][:top_k]
        return ranked, "SBERT_DIRECT"
    elif grade == "INCORRECT":
        ranked = np.argsort(tfidf_row)[::-1][:top_k]
        return ranked, "TFIDF_CORRECTIVE"
    else:  # AMBIGUOUS
        ensemble = SBERT_WEIGHT * _normalize(sbert_row) + TFIDF_WEIGHT * _normalize(tfidf_row)
        ranked   = np.argsort(ensemble)[::-1][:top_k]
        return ranked, "ENSEMBLE_AMBIGUOUS"


# ── Knowledge Refinement ──────────────────────────────────────────────────────
def refine_jd_knowledge(
    resume_embedding: np.ndarray,
    target_category: str,
    skill_emb_cache: dict,
    refinement_threshold: float = REFINEMENT_THRESHOLD,
) -> tuple:
    all_skills    = SKILL_VOCAB.get(target_category, ALL_SKILLS)
    present       = [s for s in all_skills if s in skill_emb_cache]
    if not present:
        return all_skills, []
    skill_emb_mat = np.array([skill_emb_cache[s] for s in present])
    scores        = np.dot(resume_embedding, skill_emb_mat.T)
    keep_mask     = scores >= refinement_threshold
    refined       = [s for s, keep in zip(present, keep_mask) if keep]
    if not refined:
        return present, scores.tolist()
    return refined, scores[keep_mask].tolist()


# ── ATS Rewrite ───────────────────────────────────────────────────────────────
def rewrite_resume_ats(text: str, target_category: str) -> tuple:
    rewritten, added = text, []
    target_vocab     = set(SKILL_VOCAB.get(target_category, []))
    for informal, standard in SYNONYM_MAP.items():
        if informal in text and standard not in text and standard in target_vocab:
            rewritten += " " + standard
            added.append(standard)
    present_words = set(text.split())
    for skill in target_vocab:
        if skill in rewritten:
            continue
        if set(skill.split()) & present_words:
            rewritten += " " + skill
            added.append(skill)
    return rewritten, list(set(added))


# ── Main CRAG Engine ──────────────────────────────────────────────────────────
class CRAGEngine:
    """
    Singleton-style CRAG engine that loads SBERT once and exposes
    a single `analyze(resume_text)` method for the Streamlit app.
    """

    def __init__(self):
        self._sbert            = None
        self._tfidf            = None
        self._jd_embeddings    = None
        self._skill_emb_cache  = {}
        self._grader           = CRAGRelevanceGrader()
        self._ready            = False

    def load(self, progress_callback=None):
        """Load SBERT model and pre-compute all embeddings."""
        if self._ready:
            return

        def _cb(msg):
            if progress_callback:
                progress_callback(msg)

        _cb("Loading SBERT model (all-MiniLM-L6-v2)…")
        self._sbert = SentenceTransformer("all-MiniLM-L6-v2")

        _cb("Embedding job description profiles…")
        self._jd_embeddings = self._sbert.encode(
            df_jd["jd_text"].tolist(),
            batch_size=8, show_progress_bar=False,
            convert_to_numpy=True, normalize_embeddings=True,
        )

        _cb("Pre-embedding skill vocabulary…")
        skill_embs = self._sbert.encode(
            ALL_SKILLS, batch_size=32, show_progress_bar=False,
            convert_to_numpy=True, normalize_embeddings=True,
        )
        self._skill_emb_cache = dict(zip(ALL_SKILLS, skill_embs))

        _cb("Fitting TF-IDF vectorizer…")
        self._tfidf = TfidfVectorizer(
            max_features=10_000, ngram_range=(1, 2),
            sublinear_tf=True, min_df=1, max_df=0.95,
        )
        self._tfidf.fit(df_jd["jd_text"].tolist())

        self._ready = True
        _cb("Engine ready.")

    # ── Single-resume analysis ────────────────────────────────────────────────
    def analyze(self, resume_text: str, top_k: int = 5) -> dict:
        """
        Run the full CRAG pipeline on a single resume string.

        Returns a rich dict with all intermediate and final results.
        """
        if not self._ready:
            raise RuntimeError("Call load() before analyze().")

        cleaned = clean_text(resume_text)

        # Step 1 — SBERT retrieval
        r_emb      = self._sbert.encode(
            [cleaned], convert_to_numpy=True, normalize_embeddings=True
        )[0]
        sbert_row  = np.dot(r_emb, self._jd_embeddings.T)

        # Step 2 — TF-IDF retrieval
        tfidf_vec  = self._tfidf.transform([cleaned])
        tfidf_jd   = self._tfidf.transform(df_jd["jd_text"].tolist())
        tfidf_row  = cosine_similarity(tfidf_vec, tfidf_jd)[0]

        # Step 3 — Relevance grading
        top_sbert_idx   = int(np.argmax(sbert_row))
        top_sbert_score = float(sbert_row[top_sbert_idx])
        grade           = self._grader.grade(top_sbert_score)

        # Step 4 — Corrective retrieval
        final_indices, source = corrective_retrieval(sbert_row, tfidf_row, grade, top_k)
        best_jd_idx           = int(final_indices[0])
        target_cat            = JD_CATS[best_jd_idx]

        # Top-k matches with scores
        top_k_matches = [
            {"category": JD_CATS[idx], "score": float(sbert_row[idx])}
            for idx in final_indices
        ]

        # Step 5 — Knowledge refinement
        refined_skills, skill_scores = refine_jd_knowledge(
            r_emb, target_cat, self._skill_emb_cache
        )

        # Step 6 — Skill-gap analysis
        cand_skills  = set(extract_candidate_skills(cleaned))
        req_skills   = set(refined_skills)
        transferable = sorted(cand_skills & req_skills)
        skill_gap    = sorted(req_skills - cand_skills)
        match_pct    = round(len(transferable) / max(len(req_skills), 1) * 100, 1)

        # Step 7 — ATS optimization
        rewritten_text, added_terms = rewrite_resume_ats(cleaned, target_cat)
        target_jd_text = df_jd[df_jd["category"] == target_cat]["jd_text"].values[0]
        vecs           = self._tfidf.transform([cleaned, rewritten_text, target_jd_text])
        ats_before     = float(cosine_similarity(vecs[0], vecs[2])[0, 0])
        ats_after      = float(cosine_similarity(vecs[1], vecs[2])[0, 0])

        # All JD scores for visualization
        all_jd_scores = [
            {"category": JD_CATS[i], "sbert_score": float(sbert_row[i]), "tfidf_score": float(tfidf_row[i])}
            for i in range(len(JD_CATS))
        ]

        return {
            # Core results
            "target_category":  target_cat,
            "crag_grade":       grade,
            "retrieval_source": source,
            "top_sim_score":    round(top_sbert_score, 4),
            # Skills
            "transferable":     transferable,
            "skill_gap":        skill_gap,
            "gap_size":         len(skill_gap),
            "match_pct":        match_pct,
            "refined_skills":   refined_skills,
            # ATS
            "ats_before":       round(ats_before, 4),
            "ats_after":        round(ats_after, 4),
            "ats_delta":        round(ats_after - ats_before, 4),
            "ats_terms_added":  added_terms,
            # Visualization data
            "top_k_matches":    top_k_matches,
            "all_jd_scores":    all_jd_scores,
            # Metadata
            "word_count":       len(cleaned.split()),
            "candidate_skills": sorted(cand_skills),
        }

    # ── Custom JD analysis ────────────────────────────────────────────────────
    def analyze_against_jd(self, resume_text: str, jd_text: str) -> dict:
        """
        Match a resume directly against an uploaded Job Description.

        Runs the same CRAG grading + ATS pipeline but treats the
        provided JD as the single retrieval target instead of the
        24-industry library.

        Returns a dict compatible with the library `analyze()` result
        shape so the UI can render it with the same components.
        """
        if not self._ready:
            raise RuntimeError("Call load() before analyze_against_jd().")

        cleaned_r = clean_text(resume_text)
        cleaned_j = clean_text(jd_text)

        # ── Step 1: SBERT semantic similarity ─────────────────────────────────
        r_emb = self._sbert.encode(
            [cleaned_r], convert_to_numpy=True, normalize_embeddings=True
        )[0]
        j_emb = self._sbert.encode(
            [cleaned_j], convert_to_numpy=True, normalize_embeddings=True
        )[0]
        sbert_score = float(np.dot(r_emb, j_emb))

        # ── Step 2: TF-IDF keyword similarity ─────────────────────────────────
        vecs        = self._tfidf.transform([cleaned_r, cleaned_j])
        tfidf_score = float(cosine_similarity(vecs[0], vecs[1])[0, 0])

        # ── Step 3: Relevance grading ──────────────────────────────────────────
        grade          = self._grader.grade(sbert_score)
        ensemble_score = round(
            SBERT_WEIGHT * sbert_score + TFIDF_WEIGHT * tfidf_score, 4
        )

        # ── Step 4: Closest library category (context only) ───────────────────
        sbert_row   = np.dot(r_emb, self._jd_embeddings.T)
        closest_idx = int(np.argmax(sbert_row))
        closest_cat = JD_CATS[closest_idx]

        # ── Step 5: Skill extraction from JD + resume ─────────────────────────
        jd_skills     = set(extract_candidate_skills(cleaned_j))
        resume_skills = set(extract_candidate_skills(cleaned_r))

        # Skill-gap relative to JD requirements
        transferable = sorted(resume_skills & jd_skills)
        skill_gap    = sorted(jd_skills - resume_skills)
        match_pct    = round(len(transferable) / max(len(jd_skills), 1) * 100, 1)

        # ── Step 6: ATS optimisation against the uploaded JD ──────────────────
        # Inject missing JD skills into resume and re-measure similarity
        rewritten = cleaned_r
        added     = []
        for skill in skill_gap:
            if skill not in rewritten:
                rewritten += " " + skill
                added.append(skill)

        vecs2      = self._tfidf.transform([cleaned_r, rewritten, cleaned_j])
        ats_before = float(cosine_similarity(vecs2[0], vecs2[2])[0, 0])
        ats_after  = float(cosine_similarity(vecs2[1], vecs2[2])[0, 0])

        return {
            # Mode flag for the UI
            "mode":             "custom_jd",
            # Core scores
            "sbert_score":      round(sbert_score, 4),
            "tfidf_score":      round(tfidf_score, 4),
            "ensemble_score":   ensemble_score,
            "crag_grade":       grade,
            "closest_category": closest_cat,
            # Skills
            "jd_skills":        sorted(jd_skills),
            "resume_skills":    sorted(resume_skills),
            "transferable":     transferable,
            "skill_gap":        skill_gap,
            "gap_size":         len(skill_gap),
            "match_pct":        match_pct,
            # ATS
            "ats_before":       round(ats_before, 4),
            "ats_after":        round(ats_after, 4),
            "ats_delta":        round(ats_after - ats_before, 4),
            "ats_terms_added":  added,
            # Metadata
            "word_count_resume": len(cleaned_r.split()),
            "word_count_jd":     len(cleaned_j.split()),
        }
