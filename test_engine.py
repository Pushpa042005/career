from engine import parse_skills, recommend, skill_gap


def test_short_forms():
    assert parse_skills("DSA, ML,  ") == {"data structures and algorithms", "machine learning"}


def test_backend_match():
    best = recommend("java, dsa, sql, git, rest api", "server side apis and databases")
    assert best[0][0] == "Backend Developer"


def test_gap():
    have, missing = skill_gap("html, css", "Frontend Developer")
    assert have == ["html", "css"]
    assert "react" in missing
