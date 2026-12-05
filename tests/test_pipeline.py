from jrs.bm25 import BM25Okapi
from jrs.parser import parse_resume
from jrs.preprocess import clean_text, split_skills
from jrs.skills import extract_skills, skill_gap


def test_clean_text_drops_urls_and_stopwords():
    out = clean_text("The candidate will work using Python at https://example.com for the role")
    assert "python" in out
    assert "https" not in out
    assert "the" not in out.split()


def test_skill_extraction_avoids_short_false_positives():
    skills = extract_skills("Created dashboards and used Python for analysis. Core Java experience.")
    assert "python" in skills
    assert "java" in skills
    assert "c" not in skills
    assert "r" not in skills


def test_skill_gap_coverage():
    gap = skill_gap(["python", "sql"], ["python", "sql", "aws"])
    assert gap["coverage"] == 66.7
    assert gap["missing"] == ["aws"]


def test_split_skills():
    assert split_skills("Python, SQL; AWS") == ["python", "sql", "aws"]


def test_bm25_ranks_relevant_doc_first():
    corpus = [
        "python flask recommendation tfidf cosine".split(),
        "android kotlin mobile ui".split(),
        "accounting tally gst excel".split(),
    ]
    bm25 = BM25Okapi(corpus)
    scores = bm25.scores("python recommendation cosine".split())
    assert scores[0] == max(scores)


def test_parse_resume_sections():
    text = open("data/sample_resume.txt", encoding="utf-8").read()
    parsed = parse_resume(text)
    assert "python" in parsed["skills"]
    assert parsed["education"]
    assert parsed["ats"]["score"] > 50
