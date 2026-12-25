import os
import time
import uuid

from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash)
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from utils.db import get_connection
from utils.auth import login_required, admin_required, password_stamp
from utils.skills_db import get_learned_skills
from utils.jobs_db import load_jobs_with_skills
from features import register_all
from modules.resume_parser.parser import extract_text_from_pdf
from modules.skill_extractor.extractor import extract_skills
from modules.skill_extractor.skills import SKILLS
from modules.job_matcher.matcher import match_jobs
from modules.recommendation.recommender import recommend_skills, analyze_resume

app = Flask(__name__)
app.config.from_object(Config)
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and \
        filename.rsplit(".", 1)[1].lower() in Config.ALLOWED_EXTENSIONS


MAX_FAILED_LOGINS = 5
LOCK_SECONDS = 15 * 60
_failed_logins = {}  # kept in memory, so it resets when the app restarts


def display_name(filename):
    """A safe, short name to show. Keeps Tamil and other non-English letters."""
    name = os.path.basename(filename.replace("\\", "/"))
    stem = os.path.splitext(name)[0]
    stem = "".join(c for c in stem if c.isprintable()).strip()[:80]
    return f"{stem or 'resume'}.pdf"


@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or len(password) < 6:
            flash("Fill all fields (password min 6 characters).")
            return render_template("auth/register.html")

        if len(name) > 100 or len(email) > 150:
            flash("Name (max 100) or email (max 150) is too long.")
            return render_template("auth/register.html")

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT id FROM users WHERE email = %s", (email,))
            if cur.fetchone():
                flash("Email already registered.")
                return render_template("auth/register.html")
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, generate_password_hash(password)),
            )
            conn.commit()
        finally:
            cur.close()
            conn.close()
        flash("Account created. Please log in.")
        return redirect(url_for("login"))
    return render_template("auth/register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        key = (request.remote_addr, email)
        now = time.time()
        recent = [t for t in _failed_logins.get(key, []) if now - t < LOCK_SECONDS]
        if len(recent) >= MAX_FAILED_LOGINS:
            flash("Too many wrong attempts. Please try again in 15 minutes.")
            return render_template("auth/login.html")

        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cur.fetchone()
        finally:
            cur.close()
            conn.close()

        if user and check_password_hash(user["password_hash"], password):
            _failed_logins.pop(key, None)
            session.clear()
            session["user_id"] = user["id"]
            session["pw"] = password_stamp(user["password_hash"])
            session["name"] = user["name"]
            session["is_admin"] = bool(user.get("is_admin"))
            return redirect(url_for("dashboard"))
        _failed_logins[key] = recent + [now]
        flash("Invalid email or password.")
    return render_template("auth/login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT id, filename, uploaded_at FROM resumes "
            "WHERE user_id = %s ORDER BY uploaded_at DESC",
            (session["user_id"],),
        )
        resumes = cur.fetchall()
        learned = get_learned_skills(cur, session["user_id"])
    finally:
        cur.close()
        conn.close()
    return render_template("dashboard/dashboard.html", resumes=resumes, learned=learned)


@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload_resume():
    if request.method == "POST":
        file = request.files.get("resume")
        if not file or file.filename == "" or not allowed_file(file.filename):
            flash("Please upload a PDF file.")
            return render_template("resume/upload.html")

        stored = f"{uuid.uuid4().hex}_{display_name(file.filename)}"
        # A short random name on disk; the file is deleted after reading
        path = os.path.join(Config.UPLOAD_FOLDER, f"{uuid.uuid4().hex}.pdf")
        file.save(path)

        text = extract_text_from_pdf(path)
        if not text.strip():
            flash("No text could be read from this PDF, so it was not saved. "
                  "Scanned or damaged files are not supported.")
            return redirect(url_for("upload_resume"))

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO resumes (user_id, filename, extracted_text) VALUES (%s, %s, %s)",
                (session["user_id"], stored, text),
            )
            resume_id = cur.lastrowid
            for skill in extract_skills(text):
                cur.execute(
                    "INSERT INTO resume_skills (resume_id, skill) VALUES (%s, %s)",
                    (resume_id, skill),
                )
            conn.commit()
        finally:
            cur.close()
            conn.close()
        flash("Resume uploaded and parsed.")
        return redirect(url_for("dashboard"))
    return render_template("resume/upload.html")


@app.route("/resume/<int:resume_id>")
@login_required
def resume_detail(resume_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT id, filename, uploaded_at, extracted_text FROM resumes WHERE id = %s AND user_id = %s",
            (resume_id, session["user_id"]),
        )
        resume = cur.fetchone()
        if not resume:
            flash("Resume not found.")
            return redirect(url_for("dashboard"))
        cur.execute(
            "SELECT skill FROM resume_skills WHERE resume_id = %s ORDER BY skill",
            (resume_id,),
        )
        skills = [row["skill"] for row in cur.fetchall()]
    finally:
        cur.close()
        conn.close()
    feedback = analyze_resume(resume["extracted_text"] or "")
    return render_template(
        "resume/detail.html", resume=resume, skills=skills, feedback=feedback
    )


@app.route("/resume/<int:resume_id>/matches")
@login_required
def resume_matches(resume_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT id, filename, extracted_text FROM resumes WHERE id = %s AND user_id = %s",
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

        jobs = load_jobs_with_skills(cur)
    finally:
        cur.close()
        conn.close()

    all_skills = sorted(set(resume_skills) | set(learned))
    results = match_jobs(all_skills, jobs, resume["extracted_text"] or "")
    recommendations = recommend_skills(results)
    return render_template(
        "resume/matches.html",
        resume=resume,
        results=results,
        recommendations=recommendations,
        learned=learned,
    )


@app.route("/resume/<int:resume_id>/delete", methods=["POST"])
@login_required
def delete_resume(resume_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT filename FROM resumes WHERE id = %s AND user_id = %s",
            (resume_id, session["user_id"]),
        )
        resume = cur.fetchone()
        if not resume:
            flash("Resume not found.")
            return redirect(url_for("dashboard"))

        cur.execute(
            "DELETE FROM resumes WHERE id = %s AND user_id = %s",
            (resume_id, session["user_id"]),
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

    file_path = os.path.join(Config.UPLOAD_FOLDER, resume["filename"])
    if os.path.exists(file_path):
        os.remove(file_path)

    flash("Resume deleted.")
    return redirect(url_for("dashboard"))


@app.route("/skills/learned", methods=["POST"])
@login_required
def mark_learned():
    skill = request.form.get("skill", "")
    if skill not in SKILLS:
        flash("Unknown skill.")
        return redirect(request.referrer or url_for("dashboard"))

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT IGNORE INTO user_skills (user_id, skill) VALUES (%s, %s)",
            (session["user_id"], skill),
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

    flash(f"Nice! '{skill}' added to your skills. Your job matches have been updated.")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/skills/learned/remove", methods=["POST"])
@login_required
def remove_learned():
    skill = request.form.get("skill", "")

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "DELETE FROM user_skills WHERE user_id = %s AND skill = %s",
            (session["user_id"], skill),
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

    flash(f"'{skill}' removed from your learned skills.")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/admin/jobs")
@admin_required
def admin_jobs():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        jobs = load_jobs_with_skills(cur)
        jobs.sort(key=lambda j: j["id"], reverse=True)
        for job in jobs:
            job["skills"] = sorted(job["skills"])
    finally:
        cur.close()
        conn.close()
    return render_template("admin/jobs.html", jobs=jobs, all_skills=SKILLS)


@app.route("/admin/jobs/add", methods=["POST"])
@admin_required
def admin_add_job():
    title = request.form.get("title", "").strip()[:150]
    company = request.form.get("company", "").strip()[:150]
    description = request.form.get("description", "").strip()[:15000]
    chosen = [s for s in request.form.getlist("skills") if s in SKILLS]

    if not title or not chosen:
        flash("Please enter a job title and choose at least one skill.")
        return redirect(url_for("admin_jobs"))

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO jobs (title, company, description) VALUES (%s, %s, %s)",
            (title, company, description),
        )
        job_id = cur.lastrowid
        for skill in chosen:
            cur.execute(
                "INSERT INTO job_skills (job_id, skill) VALUES (%s, %s)",
                (job_id, skill),
            )
        conn.commit()
    finally:
        cur.close()
        conn.close()

    flash(f"Job '{title}' added.")
    return redirect(url_for("admin_jobs"))


@app.route("/admin/jobs/<int:job_id>/delete", methods=["POST"])
@admin_required
def admin_delete_job(job_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM jobs WHERE id = %s", (job_id,))
        conn.commit()
    finally:
        cur.close()
        conn.close()
    flash("Job deleted.")
    return redirect(url_for("admin_jobs"))


register_all(app)


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")