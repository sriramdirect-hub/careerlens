from flask import flash, redirect, render_template, session, url_for

from utils.auth import login_required
from utils.db import get_connection
from utils.skills_db import get_learned_skills
from modules.recommendation.interview_questions import GENERAL_QUESTIONS, QUESTIONS


def _items(pairs):
    return [{"q": question, "a": answer} for question, answer in pairs]


def register(app):

    @app.route("/resume/<int:resume_id>/interview")
    @login_required
    def interview_prep(resume_id):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "SELECT id, filename FROM resumes WHERE id = %s AND user_id = %s",
                (resume_id, session["user_id"]),
            )
            resume = cur.fetchone()
            if not resume:
                flash("Resume not found.")
                return redirect(url_for("dashboard"))
            cur.execute("SELECT skill FROM resume_skills WHERE resume_id = %s", (resume_id,))
            resume_skills = {row["skill"] for row in cur.fetchall()}
            learned = set(get_learned_skills(cur, session["user_id"]))
        finally:
            cur.close()
            conn.close()

        general = _items(GENERAL_QUESTIONS)
        sections = []
        for skill in sorted(resume_skills | learned):
            if skill in QUESTIONS:
                sections.append({
                    "skill": skill,
                    "pairs": _items(QUESTIONS[skill]),
                    "learned_only": skill in learned and skill not in resume_skills,
                })

        # Every question in one list, for the "practice mode" button
        practice = [{"skill": "General", "question": i["q"], "answer": i["a"]} for i in general]
        for section in sections:
            practice += [{"skill": section["skill"], "question": i["q"], "answer": i["a"]}
                         for i in section["pairs"]]

        return render_template(
            "resume/interview.html",
            resume=resume,
            sections=sections,
            general=general,
            practice=practice,
            total=len(practice),
        )
