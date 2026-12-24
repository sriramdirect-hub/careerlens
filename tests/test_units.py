"""Fast tests of the core logic. They need no database."""
import os

from modules.job_matcher.keywords import ats_check
from modules.job_matcher.matcher import match_jobs
from modules.recommendation.interview_questions import GENERAL_QUESTIONS, QUESTIONS
from modules.recommendation.recommender import analyze_resume, recommend_skills
from modules.recommendation.roadmaps import ROADMAPS
from modules.resume_parser.parser import extract_text_from_pdf
from modules.skill_extractor.extractor import extract_skills
from modules.skill_extractor.skills import SKILLS
from utils.jobs_db import load_jobs_with_skills

from tests.conftest import GOOD_RESUME


# ---------- skill extractor ----------

def test_finds_plain_skills():
    found = extract_skills("I know Python and SQL, and I use Git every day.")
    assert {"Python", "SQL", "Git"} <= set(found)


def test_finds_skills_written_in_other_ways():
    found = set(extract_skills("JS, nodejs, Postgres, sklearn, ML, MS Excel, REST APIs, powerbi, Scrum"))
    assert {"JavaScript", "Node.js", "PostgreSQL", "Scikit-learn", "Machine Learning",
            "Excel", "REST API", "Power BI", "Agile"} <= found


def test_csharp_is_not_counted_as_c():
    found = extract_skills("Experienced in C# development")
    assert "C#" in found
    assert "C" not in found


def test_cpp_is_found():
    assert "C++" in extract_skills("Embedded work in C++ and Linux")


def test_does_not_find_a_skill_inside_another_word():
    assert "Java" not in extract_skills("I build apps with JavaScript")


def test_empty_text_has_no_skills():
    assert extract_skills("") == []
    assert extract_skills(None) == []


# ---------- job matcher ----------

JOBS = [
    {"id": 2, "title": "Chef", "company": "B", "description": "Cook food in a busy kitchen.",
     "skills": ["Leadership", "Communication", "Teamwork"]},
    {"id": 3, "title": "Empty Job", "company": "C", "description": None, "skills": []},
    {"id": 1, "title": "Python Developer", "company": "A", "description": "Build web apps with Python and Flask.",
     "skills": ["Python", "Flask", "SQL"]},
]


def test_matcher_ranks_the_best_job_first():
    results = match_jobs(["Python", "Flask", "SQL"], JOBS, "Python Flask SQL developer")
    assert results[0]["title"] == "Python Developer"
    assert [r["percent"] for r in results] == sorted((r["percent"] for r in results), reverse=True)


def test_matcher_reports_matched_and_missing_skills():
    top = match_jobs(["Python"], JOBS, "")[0]
    assert top["matched"] == ["Python"]
    assert top["missing"] == ["Flask", "SQL"]
    assert top["skill_percent"] == 33


def test_matcher_ignores_capital_letters():
    top = match_jobs(["python", "FLASK", "sql"], JOBS, "")[0]
    assert top["skill_percent"] == 100


def test_matcher_gives_a_job_without_skills_zero():
    results = {r["title"]: r for r in match_jobs(["Python"], JOBS, "Python")}
    assert results["Empty Job"]["percent"] == 0


def test_matcher_percent_stays_between_0_and_100():
    for result in match_jobs(["Python", "Flask", "SQL"], JOBS, "Python Flask SQL " * 50):
        assert 0 <= result["percent"] <= 100


# ---------- recommendations and resume score ----------

def test_recommend_skills_puts_the_most_needed_skill_first():
    results = [
        {"title": "A", "missing": ["Docker", "AWS"]},
        {"title": "B", "missing": ["Docker"]},
        {"title": "C", "missing": ["Docker", "Linux"]},
    ]
    recs = recommend_skills(results)
    assert recs[0]["skill"] == "Docker"
    assert recs[0]["count"] == 3
    assert recs[0]["jobs"] == ["A", "B", "C"]
    assert "youtube.com" in recs[0]["video"]


def test_recommend_skills_respects_the_limit():
    results = [{"title": "A", "missing": ["Docker", "AWS", "Linux", "Git", "SQL", "Python"]}]
    assert len(recommend_skills(results, limit=3)) == 3


def test_resume_score_of_a_complete_resume_is_100():
    assert analyze_resume("\n".join(GOOD_RESUME))["score"] == 100


def test_resume_score_of_nothing_is_0():
    assert analyze_resume("")["score"] == 0
    assert analyze_resume(None)["score"] == 0


def test_resume_score_gives_a_tip_for_each_failed_check():
    result = analyze_resume("Just a few words about me.")
    failed = [c for c in result["checks"] if not c["ok"]]
    assert failed and all(c["tip"] for c in failed)


# ---------- ATS keyword check ----------

def test_ats_check_finds_and_misses_keywords():
    result = ats_check("I use Python and Docker for monitoring services.",
                       "We need Python, Docker and Kubernetes. You will monitor production systems.")
    assert "Python" in result["found"] and "Docker" in result["found"]
    assert "Kubernetes" in result["missing"]
    assert "monitor" in result["found"]          # 'monitoring' counts as 'monitor'
    assert 0 < result["coverage"] < 100


def test_ats_check_understands_skill_aliases():
    result = ats_check("Built apps with JS and nodejs.", "Looking for JavaScript and Node.js skills.")
    assert result["missing"] == []


def test_ats_check_ignores_filler_words():
    result = ats_check("", "Strong experience and ability to work in a team required.")
    assert result["total"] == 0


def test_ats_check_handles_empty_input():
    assert ats_check("", "")["coverage"] == 0
    assert ats_check(None, None)["total"] == 0


# ---------- fixed data ----------

def test_every_skill_has_three_interview_questions_with_answers():
    assert set(QUESTIONS) == set(SKILLS)
    for skill, pairs in QUESTIONS.items():
        assert len(pairs) == 3, skill
        for question, answer in pairs:
            assert question.strip() and len(answer) >= 60, (skill, question)
    assert len(GENERAL_QUESTIONS) >= 3
    assert all(q.strip() and len(a) >= 60 for q, a in GENERAL_QUESTIONS)


def test_roadmaps_only_use_known_skills():
    for slug, role in ROADMAPS.items():
        assert role["title"] and role["description"]
        assert len(role["skills"]) >= 5
        assert set(role["skills"]) <= set(SKILLS), slug
        assert len(set(role["skills"])) == len(role["skills"]), slug


# ---------- helpers ----------

class FakeCursor:
    def __init__(self):
        self.last = ""

    def execute(self, sql, params=()):
        self.last = sql

    def fetchall(self):
        if "FROM jobs" in self.last:
            return [{"id": 1, "title": "A", "company": "X", "description": ""},
                    {"id": 2, "title": "B", "company": "Y", "description": ""}]
        return [{"job_id": 1, "skill": "Python"}, {"job_id": 1, "skill": "SQL"}, {"job_id": 2, "skill": "Git"}]


def test_load_jobs_with_skills_groups_skills_by_job():
    jobs = load_jobs_with_skills(FakeCursor())
    assert jobs[0]["skills"] == ["Python", "SQL"]
    assert jobs[1]["skills"] == ["Git"]


def test_pdf_text_is_read_and_the_file_is_deleted(tmp_path, make_pdf):
    path = tmp_path / "resume.pdf"
    path.write_bytes(make_pdf(["Hello CareerLens", "Python and SQL"]))
    text = extract_text_from_pdf(str(path))
    assert "Python" in text
    assert not os.path.exists(path)


def test_a_damaged_pdf_gives_empty_text_and_is_deleted(tmp_path):
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"%PDF-1.4 this is not a real pdf")
    assert extract_text_from_pdf(str(path)) == ""
    assert not os.path.exists(path)