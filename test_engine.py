"""
test_engine.py
End-to-end tests for CRAGEngine — library analysis + custom JD matching.
Run with:  python test_engine.py
"""
from crag_engine import CRAGEngine

# ── Shared fixtures ────────────────────────────────────────────────────────────
RESUME_SW = (
    "Experienced software engineer with 5 years developing scalable web applications. "
    "Proficient in Python, JavaScript, React, and REST APIs. Strong background in AWS, "
    "Docker, and Kubernetes for cloud deployments. Familiar with SQL databases, MongoDB, "
    "and data analysis using pandas. Worked in agile scrum teams with CI/CD pipelines "
    "using Git and DevOps practices. Experience with machine learning model deployment "
    "and NLP pipelines using TensorFlow and PyTorch."
)

JD_MATCHING = (
    "We are looking for a Senior Software Engineer with expertise in Python and cloud "
    "infrastructure. The ideal candidate has hands-on experience with AWS, Docker, "
    "Kubernetes, and CI/CD pipelines. Strong knowledge of REST APIs, SQL, and "
    "machine learning is required. Familiarity with agile/scrum, Git, and DevOps "
    "practices is expected. Experience with React or Node.js is a plus."
)

JD_MISMATCHED = (
    "We are seeking a Registered Nurse with 3+ years of patient care experience. "
    "Must be proficient in EHR systems, HIPAA compliance, and medical coding (ICD-10). "
    "Strong clinical assessment, pharmacology, and telemedicine skills required."
)

# ── Engine singleton ───────────────────────────────────────────────────────────
print("=" * 60)
print("Loading CRAG engine…")
engine = CRAGEngine()
engine.load()
print("Engine ready.\n")

# ══ TEST 1: Library analysis ══════════════════════════════════════════════════
print("=" * 60)
print("TEST 1 — Library analysis (24 industries)")
print("=" * 60)
result = engine.analyze(RESUME_SW)

assert "target_category"  in result, "Missing target_category"
assert "crag_grade"       in result, "Missing crag_grade"
assert "match_pct"        in result, "Missing match_pct"
assert "ats_before"       in result, "Missing ats_before"
assert result["crag_grade"] in ("CORRECT", "AMBIGUOUS", "INCORRECT")
assert 0 <= result["match_pct"] <= 100
assert 0 <= result["ats_before"] <= 1
assert 0 <= result["ats_after"]  <= 1

print(f"  Target Category   : {result['target_category']}")
print(f"  CRAG Grade        : {result['crag_grade']}")
print(f"  Retrieval Source  : {result['retrieval_source']}")
print(f"  Similarity Score  : {result['top_sim_score']}")
print(f"  Skill Match %     : {result['match_pct']}%")
print(f"  Transferable      : {result['transferable'][:5]}")
print(f"  Skill Gap (top 5) : {result['skill_gap'][:5]}")
print(f"  ATS Before        : {result['ats_before']}")
print(f"  ATS After         : {result['ats_after']}")
print(f"  ATS Delta         : {result['ats_delta']}")
print(f"  Top-k Matches     : {[m['category'] for m in result['top_k_matches']]}")
print("  ✓ TEST 1 PASSED\n")

# ══ TEST 2: Custom JD — matching resume ═══════════════════════════════════════
print("=" * 60)
print("TEST 2 — Custom JD match (resume ↔ relevant JD)")
print("=" * 60)
r2 = engine.analyze_against_jd(RESUME_SW, JD_MATCHING)

assert r2["mode"]           == "custom_jd",     "Wrong mode flag"
assert "sbert_score"        in r2,              "Missing sbert_score"
assert "tfidf_score"        in r2,              "Missing tfidf_score"
assert "ensemble_score"     in r2,              "Missing ensemble_score"
assert "crag_grade"         in r2,              "Missing crag_grade"
assert "jd_skills"          in r2,              "Missing jd_skills"
assert "transferable"       in r2,              "Missing transferable"
assert "skill_gap"          in r2,              "Missing skill_gap"
assert "match_pct"          in r2,              "Missing match_pct"
assert "ats_before"         in r2,              "Missing ats_before"
assert "ats_after"          in r2,              "Missing ats_after"
assert r2["crag_grade"]     in ("CORRECT", "AMBIGUOUS", "INCORRECT")
assert 0 <= r2["match_pct"] <= 100
assert 0 <= r2["sbert_score"] <= 1,             "SBERT score out of [0,1]"

# Matching JD should score significantly higher than mismatched
print(f"  SBERT Score       : {r2['sbert_score']}")
print(f"  TF-IDF Score      : {r2['tfidf_score']}")
print(f"  Ensemble Score    : {r2['ensemble_score']}")
print(f"  CRAG Grade        : {r2['crag_grade']}")
print(f"  Closest Category  : {r2['closest_category']}")
print(f"  JD Skills Found   : {r2['jd_skills'][:6]}")
print(f"  Transferable      : {r2['transferable'][:6]}")
print(f"  Skill Gap         : {r2['skill_gap'][:6]}")
print(f"  Match %           : {r2['match_pct']}%")
print(f"  ATS Before        : {r2['ats_before']}")
print(f"  ATS After         : {r2['ats_after']}")
print(f"  ATS Terms Added   : {r2['ats_terms_added']}")
print("  ✓ TEST 2 PASSED\n")

# ══ TEST 3: Custom JD — mismatched resume ═════════════════════════════════════
print("=" * 60)
print("TEST 3 — Custom JD match (resume ↔ mismatched JD)")
print("=" * 60)
r3 = engine.analyze_against_jd(RESUME_SW, JD_MISMATCHED)

assert r3["mode"] == "custom_jd"
# Mismatched JD should score lower than matching JD
assert r3["sbert_score"] < r2["sbert_score"], (
    f"Mismatched score ({r3['sbert_score']}) should be < matching score ({r2['sbert_score']})"
)
assert r3["match_pct"] < r2["match_pct"], (
    f"Mismatched match% ({r3['match_pct']}) should be < matching match% ({r2['match_pct']})"
)

print(f"  SBERT Score       : {r3['sbert_score']}  (expected < {r2['sbert_score']})")
print(f"  Match %           : {r3['match_pct']}%   (expected < {r2['match_pct']}%)")
print(f"  CRAG Grade        : {r3['crag_grade']}")
print(f"  Skill Gap         : {r3['skill_gap'][:6]}")
print("  ✓ TEST 3 PASSED\n")

# ══ TEST 4: Edge cases ════════════════════════════════════════════════════════
print("=" * 60)
print("TEST 4 — Edge cases")
print("=" * 60)

# Identical resume and JD → very high score
r4a = engine.analyze_against_jd(RESUME_SW, RESUME_SW)
assert r4a["sbert_score"] > 0.90, f"Identical texts should score > 0.90, got {r4a['sbert_score']}"
assert r4a["skill_gap"] == [], "Identical texts should have no skill gap"
print(f"  Identical texts score : {r4a['sbert_score']} ✓")

# Short inputs — should not crash
r4b = engine.analyze_against_jd("python developer", "python engineer needed")
assert "sbert_score" in r4b
print(f"  Short input score     : {r4b['sbert_score']} ✓")

print("  ✓ TEST 4 PASSED\n")

# ══ Summary ═══════════════════════════════════════════════════════════════════
print("=" * 60)
print("✓ ALL TESTS PASSED")
print("=" * 60)
