import csv
import io

from flask import (render_template, request, flash, Response)

from utils.auth import admin_required
from utils.db import get_connection
from modules.skill_extractor.extractor import extract_skills

MAX_ROWS = 500

SAMPLE_JOBS = [
    ("Python Developer", "TechNova", "Build backend web applications using Python and Flask.", "Python; Flask; SQL; MySQL; Git; HTML"),
    ("Data Analyst", "DataBridge", "Analyse business data, build dashboards and present insights.", "Python; SQL; Excel; Pandas; Power BI; Data Analysis"),
    ("Frontend Developer", "PixelCraft", "Build responsive user interfaces for websites.", "HTML; CSS; JavaScript; React; Git"),
    ("DevOps Engineer", "CloudOps", "Automate deployments and manage cloud infrastructure.", "Linux; Docker; Kubernetes; AWS; Git; Python"),
    ("Data Scientist", "InsightLabs", "Build models and extract insight from data.", "Python; Pandas; NumPy; Scikit-learn; Machine Learning; SQL"),
    ("Java Developer", "EnterpriseSoft", "Develop enterprise applications with Java and Spring Boot.", "Java; Spring Boot; SQL; MySQL; OOP; Git"),
    ("Business Analyst", "BizEdge", "Bridge business needs and technical teams.", "Excel; SQL; Power BI; Communication; Agile; Jira"),
    ("QA Engineer", "QualityFirst", "Test software and automate quality checks.", "Python; Selenium; Testing; SQL; Jira; Git"),
    ("Cloud Engineer", "SkyNet Systems", "Design and run cloud infrastructure.", "AWS; Azure; Linux; Docker; Python"),
    ("NLP Engineer", "LangTech", "Build language understanding systems.", "Python; NLP; spaCy; Deep Learning; PyTorch; Git"),
    ("Full Stack Developer", "CodeSphere", "Work on the frontend and backend of web apps.", "Python; Flask; JavaScript; HTML; CSS; MySQL; Git"),
    ("Mobile App Developer", "AppForge", "Build Android and iOS applications.", "Kotlin; Swift; REST API; Git; Agile"),
]


def _decode(raw):
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")  # files saved by older Excel


def register(app):

    @app.route("/admin/jobs/import/sample.csv")
    @admin_required
    def admin_sample_csv():
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["title", "company", "description", "skills"])
        writer.writerows(SAMPLE_JOBS)
        return Response(
            buf.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=sample_jobs.csv"},
        )

    @app.route("/admin/jobs/import", methods=["GET", "POST"])
    @admin_required
    def admin_import_jobs():
        report = None

        if request.method == "POST":
            file = request.files.get("csv_file")
            if not file or not file.filename.lower().endswith(".csv"):
                flash("Please choose a .csv file.")
                return render_template("admin/import_jobs.html", report=None)

            reader = csv.DictReader(io.StringIO(_decode(file.read())))
            columns = {(c or "").strip().lower() for c in (reader.fieldnames or [])}
            if not {"title", "skills"} <= columns:
                flash("The CSV needs the columns 'title' and 'skills' "
                      "(optional: 'company', 'description').")
                return render_template("admin/import_jobs.html", report=None)

            rows = list(reader)
            truncated = len(rows) > MAX_ROWS
            rows = rows[:MAX_ROWS]

            imported = 0
            skipped = []

            conn = get_connection()
            cur = conn.cursor()
            try:
                cur.execute("SELECT title, company FROM jobs")
                existing = {((t or "").lower(), (c or "").lower()) for t, c in cur.fetchall()}

                for line_no, raw_row in enumerate(rows, start=2):
                    row = {(k or "").strip().lower(): (v or "").strip()
                           for k, v in raw_row.items() if k}
                    title = row.get("title", "")[:150]
                    company = row.get("company", "")[:150]
                    description = row.get("description", "")[:15000]
                    skills_text = row.get("skills", "")

                    if not title:
                        skipped.append((line_no, "missing title"))
                        continue
                    skills = extract_skills(skills_text)
                    if not skills:
                        skipped.append((line_no, f"no known skills in '{skills_text[:40]}'"))
                        continue
                    key = (title.lower(), company.lower())
                    if key in existing:
                        skipped.append((line_no, f"'{title}' already exists"))
                        continue

                    cur.execute(
                        "INSERT INTO jobs (title, company, description) VALUES (%s, %s, %s)",
                        (title, company, description),
                    )
                    job_id = cur.lastrowid
                    for skill in skills:
                        cur.execute(
                            "INSERT INTO job_skills (job_id, skill) VALUES (%s, %s)",
                            (job_id, skill),
                        )
                    existing.add(key)
                    imported += 1
                conn.commit()
            finally:
                cur.close()
                conn.close()

            report = {
                "imported": imported,
                "skipped": skipped[:50],
                "skipped_count": len(skipped),
                "truncated": truncated,
            }

        return render_template("admin/import_jobs.html", report=report)