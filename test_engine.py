"""Quick end-to-end test of the CRAG engine."""
from crag_engine import CRAGEngine

SAMPLE = (
    "Experienced software engineer with 5 years developing scalable web applications. "
    "Proficient in Python, JavaScript, React, and REST APIs. Strong background in AWS, "
    "Docker, and Kubernetes for cloud deployments. Familiar with SQL databases, MongoDB, "
    "and data analysis using pandas. Worked in agile scrum teams with CI/CD pipelines "
    "using Git and DevOps practices. Experience with machine learning model deployment "
    "and NLP pipelines using TensorFlow and PyTorch."
)

print("Loading engine...")
engine = CRAGEngine()
engine.load()

print("Running analysis...")
result = engine.analyze(SAMPLE)

print("\n=== CRAG Analysis Result ===")
print(f"Target Category   : {result['target_category']}")
print(f"CRAG Grade        : {result['crag_grade']}")
print(f"Retrieval Source  : {result['retrieval_source']}")
print(f"Similarity Score  : {result['top_sim_score']}")
print(f"Skill Match %     : {result['match_pct']}%")
print(f"Transferable      : {result['transferable'][:5]}")
print(f"Skill Gap (top 5) : {result['skill_gap'][:5]}")
print(f"ATS Before        : {result['ats_before']}")
print(f"ATS After         : {result['ats_after']}")
print(f"ATS Delta         : {result['ats_delta']}")
print(f"Top-k Matches     : {[m['category'] for m in result['top_k_matches']]}")
print("\nAll keys:", list(result.keys()))
print("\n✓ Engine test passed!")
