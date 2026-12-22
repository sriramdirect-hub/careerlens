from flask import render_template, request, session, flash, redirect, url_for

from utils.auth import login_required
from utils.db import get_connection
from utils.skills_db import get_learned_skills
from modules.skill_extractor.extractor import extract_skills
from modules.job_matcher.matcher import match_jobs
from modules.job_matcher.keywords import ats_check
from modules.recommendation.recommender import recommend_skills


def register(app):

    @app.route("/resume/<int:resume_id>/check-job", methods=["GET", "POST"])
    @login_required
    def check_job(resume_id):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "SELECT id, filename, extracted_text FROM resumes "
                "WHERE id = %s AND user_id = %s",
                (resume_id, session["user_id"]),
            )
            resume = cur.fetchone()
            if not resume:
                flash("Resume not found.")
                return redirect(url_for("dashboard"))

            cur.execute(
                "SELECT skill FROM resume_skills WHERE resume_id = %s",
                (resume_id,),
            )
            resume_skills = [row["skill"] for row in cur.fetchall()]
            learned = get_learned_skills(cur, session["user_id"])
        finally:
            cur.close()
            conn.close()

        title = ""
        description = ""
        result = None
        ats = None
        recommendations = []

        if request.method == "POST":
            title = request.form.get("title", "").strip()[:150]
            description = request.form.get("description", "").strip()[:20000]
            required = extract_skills(description)

            if len(description) < 30:
                flash("Please paste the full job description.")
            elif not required:
                flash("We couldn't find any known skills in that text. "
                      "Try pasting the full job description.")
            else:
                job = {
                    "id": 0,
                    "title": title or "Pasted job",
                    "company": "",
                    "description": description,
                    "skills": required,
                }
                have = sorted(set(resume_skills) | set(learned))
                result = match_jobs(have, [job], resume["extracted_text"] or "")[0]
                recommendations = recommend_skills([result], limit=50)
                ats = ats_check(resume["extracted_text"] or "", description)

        return render_template(
            "resume/check_job.html",
            resume=resume,
            title=title,
            description=description,
            result=result,
            ats=ats,
            recommendations=recommendations,
            learned=learned,
        )