import json
from pathlib import Path

import pytest

from eval import compare_skills
from extractor import Job
from synonyms import SYNONYMS, canonicalize

EXPECTED_FILES = sorted((Path(__file__).parent / "expected").glob("*.json"))


def test_maps_variant_to_canonical():
    assert canonicalize("Amazon Elastic Compute Cloud") == "EC2"

def test_ignores_case_and_extra_whitespace():
    assert canonicalize("  Large   Language  MODELS ") == "LLMs"

def test_unknown_skill_is_preserved():
    assert canonicalize(" FastAPI ") == "FastAPI"

def test_only_matches_whole_name():
    assert canonicalize("AWS Config rules") == "AWS Config rules"
    assert canonicalize("Spark Streaming") == "Spark Streaming"

@pytest.mark.parametrize("name", ["Conversational English", "Teamwork", "ETL", "ELT"])
def test_meaning_changing_equivalences_are_excluded(name):
    assert canonicalize(name) == name

def test_no_chained_synonyms():
    for canonical in SYNONYMS.values():
        assert canonicalize(canonical) == canonical

@pytest.mark.parametrize("path", EXPECTED_FILES, ids=lambda p: p.stem)
def test_expected_skills_are_not_altered(path):
    expected = json.loads(path.read_text(encoding="utf-8"))
    for field in ("required_skills", "nice_to_have"):
        assert [canonicalize(name) for name in expected[field]] == expected[field]

def test_job_canonicalizes_and_deduplicates():
    job = Job.model_validate({
        "job_title": "Data Engineer",
        "enterprise": "Acme",
        "required_skills": [{"name": "Apache Spark"}, {"name": "PySpark"}, {"name": "k8s"}],
        "nice_to_have": [{"name": "Spark"}],
        "seniority": "not_specified",
    })
    assert [s.name for s in job.required_skills] == ["Apache Spark", "Kubernetes"]
    assert [s.name for s in job.nice_to_have] == ["Apache Spark"]

def test_compare_skills_applies_synonyms():
    r = compare_skills(["Retrieval-Augmented Generation"], ["RAG"])
    assert r["f1_score"] == 1.0
