import json
import math
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent / "data"

# Short forms people type, mapped to the names used in careers.json
ALIASES = {
    "dsa": "data structures and algorithms",
    "data structures": "data structures and algorithms",
    "ml": "machine learning",
    "dl": "deep learning",
    "js": "javascript",
    "c": "c programming",
    "cybersecurity": "cyber security",
    "cloud": "cloud computing",
}


def load_json(name):
    with open(DATA / name, encoding="utf-8") as f:
        return json.load(f)


CAREERS = load_json("careers.json")
LEARNING = load_json("learning.json")


def parse_skills(text):
    """Turn 'Python, DSA' into {'python', 'data structures and algorithms'}."""
    items = [s.strip().lower() for s in text.split(",")]
    return {ALIASES.get(s, s) for s in items if s}


def skill_score(skills, role):
    """Core skills count twice as much as extra skills. Returns 0 to 1."""
    info = CAREERS[role]
    total = 2 * len(info["core"]) + len(info["extra"])
    got = 2 * len(skills & set(info["core"])) + len(skills & set(info["extra"]))
    return got / total


STOP_WORDS = {"a", "am", "an", "and", "are", "as", "at", "be", "but", "by", "find", "for",
              "from", "have", "in", "is", "it", "me", "my", "of", "on", "or", "side",
              "so", "system", "that", "the", "to", "very", "want", "with"}


def words(text):
    return [w for w in re.findall(r"\b\w\w+\b", text.lower()) if w not in STOP_WORDS]


def interest_scores(interests):
    """How similar the interest text is to each career description (TF-IDF)."""
    roles = list(CAREERS)
    if not interests.strip():
        return {r: 0.0 for r in roles}
    docs = [Counter(words(CAREERS[r]["description"])) for r in roles]
    docs.append(Counter(words(interests)))
    seen_in = Counter(w for d in docs for w in d)

    vectors = []
    for d in docs:
        v = {w: n * (math.log((1 + len(docs)) / (1 + seen_in[w])) + 1) for w, n in d.items()}
        length = math.sqrt(sum(x * x for x in v.values())) or 1
        vectors.append({w: x / length for w, x in v.items()})

    mine = vectors[-1]
    return {r: sum(x * v.get(w, 0) for w, x in mine.items()) for r, v in zip(roles, vectors)}


def recommend(skills_text, interests, top=3):
    skills = parse_skills(skills_text)
    liked = interest_scores(interests)
    results = [
        (role, round(100 * (0.7 * skill_score(skills, role) + 0.3 * liked[role]), 1))
        for role in CAREERS
    ]
    return sorted(results, key=lambda x: x[1], reverse=True)[:top]


def skill_gap(skills_text, role):
    """Skills you have, and skills to learn (core first)."""
    skills = parse_skills(skills_text)
    needed = CAREERS[role]["core"] + CAREERS[role]["extra"]
    have = [s for s in needed if s in skills]
    missing = [s for s in needed if s not in skills]
    return have, missing


def next_step(skill):
    return LEARNING.get(skill, "Find a beginner course and build one small project.")
