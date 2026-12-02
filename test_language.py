import json
from pathlib import Path

import pytest

from extractor import parse_response
from language import is_spanish, spanish_metrics


@pytest.mark.parametrize("name", [
    "Documentación técnica",
    "Pipelines de datos",
    "Validacion de datos",
    # not in synonyms.json
    "Trabajo en equipo",
    "Liderazgo",
    "Adaptabilidad",
    "Modelado dimensional y gobierno",
])
def test_detects_spanish(name):
    assert is_spanish(name)

def test_english_expected_skills_are_not_flagged():
    for path in (Path(__file__).parent / "expected").glob("*.json"):
        expected = json.loads(path.read_text(encoding="utf-8"))
        names = expected["required_skills"] + expected["nice_to_have"]
        assert spanish_metrics(names)["skills"] == []

def test_counts_raw_output_before_canonicalization_and_dedup():
    output = json.dumps({
        "job_title": "not_specified",
        "enterprise": "not_specified",
        "required_skills": [{"name": "Data pipelines"}, {"name": "Pipelines de datos"}],
        "nice_to_have": [{"name": "Documentación técnica"}],
        "seniority": "not_specified",
    })
    job, raw_skills, response = parse_response(output)

    assert [s.name for s in job.required_skills] == ["Data pipelines"]
    assert [s.name for s in job.nice_to_have] == ["Technical documentation"]
    assert response == json.loads(output)
    assert spanish_metrics(raw_skills) == {
        "count": 2,
        "total": 3,
        "skills": ["Pipelines de datos", "Documentación técnica"],
    }
