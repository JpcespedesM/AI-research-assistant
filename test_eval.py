import pytest

from eval import compare_skills, normalize_text


def test_normalize_strips_whitespace():
    assert normalize_text("  Python ") == "python"

def test_normalize_lowercases():
    assert normalize_text("AWS") == "aws"

def test_normalize_empty_string():
    assert normalize_text("") == ""

def test_exact_match():
    r = compare_skills(["Python", "AWS"], ["Python", "AWS"])
    assert sorted(r["true_positives"]) == ["aws", "python"]
    assert r["false_positives"] == []
    assert r["false_negatives"] == []
    assert r["precision"] == 1.0
    assert r["recall"] == 1.0
    assert r["f1_score"] == 1.0

def test_case_insensitive():
    r = compare_skills(["python", "AWS"], ["Python", "aws"])
    assert sorted(r["true_positives"]) == ["aws", "python"]
    assert r["false_positives"] == []
    assert r["false_negatives"] == []
    assert r["f1_score"] == 1.0

def test_surrounding_whitespace_ignored():
    r = compare_skills([" Python "], ["python"])
    assert r["true_positives"] == ["python"]
    assert r["false_positives"] == []
    assert r["false_negatives"] == []

def test_partial_match():
    r = compare_skills(["Python", "SQL"], ["Python", "AWS"])
    assert r["true_positives"] == ["python"]
    assert r["false_positives"] == ["sql"]
    assert r["false_negatives"] == ["aws"]
    assert r["precision"] == 0.5
    assert r["recall"] == 0.5
    assert r["f1_score"] == 0.5

def test_no_overlap():
    r = compare_skills(["Java"], ["Python"])
    assert r["true_positives"] == []
    assert r["false_positives"] == ["java"]
    assert r["false_negatives"] == ["python"]
    assert r["precision"] == 0
    assert r["recall"] == 0
    assert r["f1_score"] == 0

def test_duplicates_collapse():
    r = compare_skills(["Python", "python"], ["Python"])
    assert r["true_positives"] == ["python"]
    assert r["false_positives"] == []
    assert r["precision"] == 1.0

def test_both_empty():
    r = compare_skills([], [])
    assert r["true_positives"] == []
    assert r["false_positives"] == []
    assert r["false_negatives"] == []
    assert r["precision"] == 1
    assert r["recall"] == 1
    assert r["f1_score"] == 1


def test_predicted_empty():
    r = compare_skills([], ["Python"])
    assert r["false_negatives"] == ["python"]
    assert r["precision"] == 0
    assert r["recall"] == 0
    assert r["f1_score"] == 0


def test_expected_empty():
    r = compare_skills(["Python"], [])
    assert r["false_positives"] == ["python"]
    assert r["precision"] == 0
    assert r["recall"] == 0
    assert r["f1_score"] == 0
