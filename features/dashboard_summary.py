from flask import session

from utils.db import get_connection
from utils.jobs_db import load_jobs_with_skills
from utils.skills_db import get_learned_skills
from modules.job_matcher.matcher import match_jobs
from modules.recommendation.recommender import analyze_resume
from modules.recommendation.roadmaps import ROADMAPS


def build_summary(user_id):
    """Numbers for the dashboard: latest resume score, best job match, skills
    and the next roadmap step."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT COUNT(*) AS n FROM resumes WHERE user_id = %s", (user_id,))
        resume_count = cur.fetchone()["n"]
        cur.execute(
            "SELECT id, filename, extracted_text FROM resumes WHERE user_id = %s "
            "ORDER BY uploaded_at DESC, id DESC LIMIT 1",
            (user_id,),
        )
        latest = cur.fetchone()
        learned = get_learned_skills(cur, user_id)

        summary = {"has_resume": bool(latest), "resume_count": resume_count,
                   "learned_count": len(learned)}
        if not latest:
            return summary

        cur.execute("SELECT skill FROM resume_skills WHERE resume_id = %s", (latest["id"],))
        resume_skills = [row["skill"] for row in cur.fetchall()]
        jobs = load_jobs_with_skills(cur)
    finally:
        cur.close()
        conn.close()

    text = latest["extracted_text"] or ""
    have = set(resume_skills) | set(learned)
    results = match_jobs(sorted(have), jobs, text)
    best = results[0] if results else None

    # The roadmap that is closest to being finished, and its next skill
    next_step = None
    candidates = []
    for slug, role in ROADMAPS.items():
        done = [s for s in role["skills"] if s in have]
        if len(done) < len(role["skills"]):
            candidates.append((len(done) / len(role["skills"]), slug, role))
    if candidates:
        fraction, slug, role = max(candidates, key=lambda c: c[0])
        next_step = {
            "slug": slug,
            "role": role["title"],
            "percent": round(fraction * 100),
            "skill": next(s for s in role["skills"] if s not in have),
        }

    summary.update({
        "resume_id": latest["id"],
        "resume_name": latest["filename"].split("_", 1)[-1],
        "score": analyze_resume(text)["score"],
        "best": best,
        "skill_count": len(resume_skills),
        "job_count": len(jobs),
        "next_step": next_step,
    })
    return summary


def register(app):

    @app.context_processor
    def add_dashboard_summary():
        def dashboard_summary():
            if "user_id" not in session:
                return {}
            return build_summary(session["user_id"])
        return {"dashboard_summary": dashboard_summary}