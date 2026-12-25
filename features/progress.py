from collections import OrderedDict

from flask import render_template, session

from utils.auth import login_required
from utils.db import get_connection
from utils.jobs_db import load_jobs_with_skills
from modules.job_matcher.matcher import match_jobs
from modules.recommendation.recommender import analyze_resume

MAX_RESUMES = 12


def _delta(first, last):
    change = last - first
    return {"value": change, "arrow": "▲" if change > 0 else ("▼" if change < 0 else "•"),
            "kind": "up" if change > 0 else ("down" if change < 0 else "same")}


def register(app):

    @app.route("/progress")
    @login_required
    def progress():
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "SELECT id, filename, extracted_text, uploaded_at FROM resumes "
                "WHERE user_id = %s ORDER BY uploaded_at DESC, id DESC LIMIT %s",
                (session["user_id"], MAX_RESUMES),
            )
            rows = list(reversed(cur.fetchall()))  # oldest first

            skills_by_resume = {}
            if rows:
                ids = [r["id"] for r in rows]
                marks = ", ".join(["%s"] * len(ids))
                cur.execute(f"SELECT resume_id, skill FROM resume_skills WHERE resume_id IN ({marks})", ids)
                for item in cur.fetchall():
                    skills_by_resume.setdefault(item["resume_id"], []).append(item["skill"])

            jobs = load_jobs_with_skills(cur)
            cur.execute(
                "SELECT skill, learned_at FROM user_skills WHERE user_id = %s ORDER BY learned_at, id",
                (session["user_id"],),
            )
            learned_rows = cur.fetchall()
        finally:
            cur.close()
            conn.close()

        # One entry per upload: its score, skills and best job match (against today's jobs)
        entries = []
        learned = {item["skill"] for item in learned_rows}
        for row in rows:
            skills = skills_by_resume.get(row["id"], [])
            text = row["extracted_text"] or ""
            results = match_jobs(sorted(set(skills) | learned), jobs, text)
            entries.append({
                "id": row["id"],
                "name": row["filename"].split("_", 1)[-1],
                "date": row["uploaded_at"].strftime("%d %b %Y"),
                "label": row["uploaded_at"].strftime("%d %b"),
                "score": analyze_resume(text)["score"],
                "skill_count": len(skills),
                "best": results[0]["percent"] if results else 0,
                "best_title": results[0]["title"] if results else "",
            })

        deltas = None
        if len(entries) >= 2:
            deltas = {
                "score": _delta(entries[0]["score"], entries[-1]["score"]),
                "best": _delta(entries[0]["best"], entries[-1]["best"]),
                "skills": _delta(entries[0]["skill_count"], entries[-1]["skill_count"]),
            }

        # Skills learned, counted up day by day
        by_day = OrderedDict()
        for item in learned_rows:
            by_day.setdefault(item["learned_at"].date(), []).append(item["skill"])
        learned_labels, learned_totals, running = [], [], 0
        for day, skills in by_day.items():
            running += len(skills)
            learned_labels.append(day.strftime("%d %b"))
            learned_totals.append(running)
        learned_list = [{"skill": i["skill"], "date": i["learned_at"].strftime("%d %b %Y")}
                        for i in reversed(learned_rows)]

        return render_template(
            "progress.html",
            entries=entries,
            deltas=deltas,
            learned_labels=learned_labels,
            learned_totals=learned_totals,
            learned_list=learned_list,
        )