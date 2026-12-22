from flask import abort, render_template, request, session

from utils.auth import login_required
from utils.db import get_connection
from utils.skills_db import get_learned_skills
from modules.recommendation.roadmaps import ROADMAPS
from modules.recommendation.recommender import _learn_links


def _load_context():
    """Work out which resume is selected and which skills count as 'done'."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT id, filename, uploaded_at FROM resumes WHERE user_id = %s "
            "ORDER BY uploaded_at DESC, id DESC",
            (session["user_id"],),
        )
        resumes = cur.fetchall()

        # Only the user's own resumes can be selected; anything else falls back
        # to the newest resume.
        ids = [r["id"] for r in resumes]
        wanted = request.args.get("resume", type=int)
        selected_id = wanted if wanted in ids else (ids[0] if ids else None)

        resume_skills = set()
        if selected_id:
            cur.execute(
                "SELECT skill FROM resume_skills WHERE resume_id = %s",
                (selected_id,),
            )
            resume_skills = {row["skill"] for row in cur.fetchall()}
        learned = set(get_learned_skills(cur, session["user_id"]))
    finally:
        cur.close()
        conn.close()

    # The checkbox is on by default; ?learned=0 switches it off
    include_learned = request.args.getlist("learned")[-1:] != ["0"]
    have = (resume_skills | learned) if include_learned else resume_skills
    return {
        "resumes": resumes,
        "selected_id": selected_id,
        "resume_skills": resume_skills,
        "learned": learned,
        "learned_count": len(learned),
        "include_learned": include_learned,
        "have": have,
    }


def _progress(skills, have):
    done = [s for s in skills if s in have]
    return len(done), len(skills)


def register(app):

    @app.route("/roadmap")
    @login_required
    def roadmap_index():
        ctx = _load_context()
        roles = []
        for slug, role in ROADMAPS.items():
            done, total = _progress(role["skills"], ctx["have"])
            roles.append({
                "slug": slug,
                "title": role["title"],
                "description": role["description"],
                "done": done,
                "total": total,
                "percent": round(done / total * 100),
            })
        return render_template("roadmap/index.html", roles=roles, **ctx)

    @app.route("/roadmap/<slug>")
    @login_required
    def roadmap_detail(slug):
        role = ROADMAPS.get(slug)
        if not role:
            abort(404)
        ctx = _load_context()

        steps = []
        next_found = False
        for number, skill in enumerate(role["skills"], start=1):
            done = skill in ctx["have"]
            is_next = (not done) and (not next_found)
            if is_next:
                next_found = True
            steps.append({
                "number": number,
                "skill": skill,
                "done": done,
                "next": is_next,
                # done only because the user marked it as learned
                "learned_only": done and skill not in ctx["resume_skills"],
                **_learn_links(skill),
            })

        done_count, total = _progress(role["skills"], ctx["have"])
        selected = next((r for r in ctx["resumes"] if r["id"] == ctx["selected_id"]), None)
        return render_template(
            "roadmap/detail.html",
            role=role,
            steps=steps,
            done=done_count,
            total=total,
            percent=round(done_count / total * 100),
            selected=selected,
            **ctx,
        )