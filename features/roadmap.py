from flask import render_template, session, abort

from utils.auth import login_required
from utils.db import get_connection
from utils.skills_db import get_learned_skills
from modules.recommendation.roadmaps import ROADMAPS
from modules.recommendation.recommender import _learn_links


def _my_skills():
    """All skills from the user's resumes plus the skills they marked as learned."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT DISTINCT rs.skill FROM resume_skills rs "
            "JOIN resumes r ON r.id = rs.resume_id WHERE r.user_id = %s",
            (session["user_id"],),
        )
        from_resumes = {row["skill"] for row in cur.fetchall()}
        learned = set(get_learned_skills(cur, session["user_id"]))
    finally:
        cur.close()
        conn.close()
    return from_resumes | learned


def _progress(skills, have):
    done = [s for s in skills if s in have]
    return len(done), len(skills)


def register(app):

    @app.route("/roadmap")
    @login_required
    def roadmap_index():
        have = _my_skills()
        roles = []
        for slug, role in ROADMAPS.items():
            done, total = _progress(role["skills"], have)
            roles.append({
                "slug": slug,
                "title": role["title"],
                "description": role["description"],
                "done": done,
                "total": total,
                "percent": round(done / total * 100),
            })
        return render_template("roadmap/index.html", roles=roles)

    @app.route("/roadmap/<slug>")
    @login_required
    def roadmap_detail(slug):
        role = ROADMAPS.get(slug)
        if not role:
            abort(404)
        have = _my_skills()

        steps = []
        next_found = False
        for number, skill in enumerate(role["skills"], start=1):
            done = skill in have
            is_next = (not done) and (not next_found)
            if is_next:
                next_found = True
            steps.append({
                "number": number,
                "skill": skill,
                "done": done,
                "next": is_next,
                **_learn_links(skill),
            })

        done_count, total = _progress(role["skills"], have)
        return render_template(
            "roadmap/detail.html",
            role=role,
            steps=steps,
            done=done_count,
            total=total,
            percent=round(done_count / total * 100),
        )