from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from flask import send_file, session, flash, redirect, url_for
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle)

from utils.auth import login_required
from utils.db import get_connection
from utils.skills_db import get_learned_skills
from modules.job_matcher.matcher import match_jobs
from modules.recommendation.recommender import recommend_skills, analyze_resume

PURPLE = colors.HexColor("#4338ca")


def _load(resume_id):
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
            return None

        cur.execute(
            "SELECT skill FROM resume_skills WHERE resume_id = %s ORDER BY skill",
            (resume_id,),
        )
        resume_skills = [row["skill"] for row in cur.fetchall()]
        learned = get_learned_skills(cur, session["user_id"])

        cur.execute("SELECT id, title, company, description FROM jobs")
        jobs = cur.fetchall()
        for job in jobs:
            cur.execute("SELECT skill FROM job_skills WHERE job_id = %s", (job["id"],))
            job["skills"] = [row["skill"] for row in cur.fetchall()]
    finally:
        cur.close()
        conn.close()

    all_skills = sorted(set(resume_skills) | set(learned))
    results = match_jobs(all_skills, jobs, resume["extracted_text"] or "")
    return {
        "resume": resume,
        "skills": all_skills,
        "learned": learned,
        "results": results,
        "recommendations": recommend_skills(results),
        "feedback": analyze_resume(resume["extracted_text"] or ""),
    }


def _build_pdf(data, user_name):
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                            title="CareerLens Report", author="CareerLens")
    ss = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=ss["Title"], fontSize=22, textColor=PURPLE, spaceAfter=2)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=PURPLE, spaceBefore=14, spaceAfter=6)
    body = ss["Normal"]
    small = ParagraphStyle("s", parent=body, fontSize=8.5, leading=11)

    resume_name = data["resume"]["filename"].split("_", 1)[-1]
    story = [
        Paragraph("CareerLens Report", title),
        Paragraph(f"Prepared for <b>{escape(user_name)}</b> &middot; {date.today():%d %b %Y}", body),
        Paragraph(f"Resume: {escape(resume_name)}", body),
    ]

    # Resume score
    fb = data["feedback"]
    story.append(Paragraph(f"Resume score: {fb['score']}/100", h2))
    rows = [[Paragraph("<b>Check</b>", small), Paragraph("<b>Status</b>", small),
             Paragraph("<b>Tip</b>", small)]]
    for c in fb["checks"]:
        rows.append([
            Paragraph(escape(c["label"]), small),
            Paragraph("OK" if c["ok"] else "Improve", small),
            Paragraph("" if c["ok"] else escape(c["tip"]), small),
        ])
    t = Table(rows, colWidths=[4.6 * cm, 2 * cm, 10.4 * cm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2ff")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d1d5db")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t)

    # Skills
    story.append(Paragraph("Skills found", h2))
    story.append(Paragraph(escape(", ".join(data["skills"])) or "No skills detected.", body))

    # Top matches
    story.append(Paragraph("Top job matches", h2))
    rows = [[Paragraph(f"<b>{h}</b>", small) for h in
             ("Job", "Match", "Skills", "Still missing")]]
    for r in data["results"][:8]:
        rows.append([
            Paragraph(f"{escape(r['title'])}<br/>{escape(r['company'] or '')}", small),
            Paragraph(f"{r['percent']}%", small),
            Paragraph(f"{r['skill_percent']}%", small),
            Paragraph(escape(", ".join(r["missing"])) or "Nothing", small),
        ])
    t = Table(rows, colWidths=[5 * cm, 1.8 * cm, 1.8 * cm, 8.4 * cm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2ff")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d1d5db")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t)

    # Skills to learn
    story.append(Paragraph("Skills to learn next", h2))
    if data["recommendations"]:
        for rec in data["recommendations"]:
            n = rec["count"]
            story.append(Paragraph(
                f"<b>{escape(rec['skill'])}</b>: needed by {n} job{'s' if n != 1 else ''} "
                f"({escape(', '.join(rec['jobs'][:4]))})", body))
            story.append(Spacer(1, 3))
    else:
        story.append(Paragraph("Nothing: you match every skill in the job list.", body))

    doc.build(story)
    buf.seek(0)
    return buf


def register(app):

    @app.route("/resume/<int:resume_id>/report.pdf")
    @login_required
    def resume_report(resume_id):
        data = _load(resume_id)
        if not data:
            flash("Resume not found.")
            return redirect(url_for("dashboard"))
        pdf = _build_pdf(data, session.get("name", ""))
        name = data["resume"]["filename"].split("_", 1)[-1].rsplit(".", 1)[0]
        return send_file(pdf, mimetype="application/pdf", as_attachment=True,
                         download_name=f"CareerLens_Report_{name}.pdf")