"""Shared test setup.

The tests use their OWN database (careerlens_test), never your real one,
because every test empties the tables before it runs."""
import io
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

TEST_DB = os.getenv("TEST_DB_NAME", "careerlens_test")
if TEST_DB == "careerlens":
    raise RuntimeError("TEST_DB_NAME must not be your real database. Use careerlens_test.")

# Set before the app is imported, so the app connects to the test database
os.environ["DB_NAME"] = TEST_DB
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ["MAIL_USERNAME"] = ""     # tests never send real emails
os.environ["MAIL_PASSWORD"] = ""
os.environ.pop("DB_SSL", None)
os.environ.pop("PRODUCTION", None)

import mysql.connector  # noqa: E402
import pytest  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402

from config import Config  # noqa: E402

TABLES = ["password_resets", "user_skills", "resume_skills", "resumes",
          "job_skills", "jobs", "users"]

GOOD_RESUME = [
    "Alex Morgan",
    "alex.morgan@example.com | +91 98765 43210",
    "linkedin.com/in/alexmorgan | github.com/alexmorgan",
    "Summary",
    "Developer who builds web applications and machine learning projects with strong problem solving.",
    "Skills",
    "Python, SQL, Flask, MySQL, HTML, CSS, JavaScript, Git, Docker, Pandas, Machine Learning, Communication",
    "Projects",
    "Student Result Portal built with Flask and MySQL, used by 300 students.",
    "House Price Predictor with Scikit-learn that reached 87% accuracy.",
    "Experience",
    "Software Intern at BrightTech. Wrote SQL queries and Python scripts that cut report time by 40%.",
    "Education",
    "B.Sc. Information Technology, 2026",
] + ["Additional detail about teamwork and agile delivery in student projects."] * 12


def _connect():
    return mysql.connector.connect(**Config.DB_CONFIG)


@pytest.fixture(scope="session")
def database():
    """Skip the database tests (not the unit tests) if the test database is missing."""
    try:
        conn = _connect()
    except Exception as error:
        pytest.skip(f"Test database '{TEST_DB}' is not available: {error}")
    cur = conn.cursor()
    cur.execute("SHOW TABLES")
    tables = {row[0] for row in cur.fetchall()}
    cur.close()
    conn.close()
    missing = [t for t in TABLES if t not in tables]
    if missing:
        pytest.skip(f"Run database/schema.sql on '{TEST_DB}' first (missing tables: {missing})")
    return TEST_DB


@pytest.fixture
def clean_db(database):
    conn = _connect()
    cur = conn.cursor()
    cur.execute("SET FOREIGN_KEY_CHECKS = 0")
    for table in TABLES:
        cur.execute(f"TRUNCATE TABLE {table}")
    cur.execute("SET FOREIGN_KEY_CHECKS = 1")
    conn.commit()
    cur.close()
    conn.close()


class DB:
    """Tiny helper so tests can look at the database directly."""

    def run(self, sql, params=()):
        conn = _connect()
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall() if cur.description else []
        conn.commit()
        cur.close()
        conn.close()
        return rows

    def one(self, sql, params=()):
        rows = self.run(sql, params)
        return rows[0][0] if rows else None


@pytest.fixture
def db(clean_db):
    return DB()


@pytest.fixture(scope="session")
def flask_app(database):
    from app import app
    app.config["WTF_CSRF_ENABLED"] = False   # one test switches it back on
    return app


@pytest.fixture
def client(flask_app, clean_db):
    return flask_app.test_client()


@pytest.fixture
def make_pdf():
    def build(lines=None):
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        y = 800
        for line in (lines or GOOD_RESUME):
            pdf.drawString(50, y, line)
            y -= 18
            if y < 60:
                pdf.showPage()
                y = 800
        pdf.save()
        return buffer.getvalue()
    return build


@pytest.fixture
def signup():
    """Register an account and log in."""
    def do(client, name="Test User", email="user@example.com", password="secret1"):
        client.post("/register", data={"name": name, "email": email, "password": password})
        client.post("/login", data={"email": email, "password": password})
        return client
    return do


@pytest.fixture
def upload(make_pdf):
    def do(client, lines=None, name="resume.pdf"):
        return client.post("/upload", data={"resume": (io.BytesIO(make_pdf(lines)), name)},
                           content_type="multipart/form-data")
    return do


@pytest.fixture
def seed_jobs(db):
    """A few jobs with known skills. The best match for the sample resume is deliberately last."""
    jobs = [
        ("DevOps Engineer", "CloudOps", "Automate deployments and manage infrastructure.",
         ["Linux", "Docker", "Kubernetes", "AWS", "Git", "Python"]),
        ("Frontend Developer", "PixelCraft", "Build user interfaces for websites.",
         ["HTML", "CSS", "JavaScript", "React", "Git"]),
        ("Data Analyst", "DataBridge", "Analyse business data and build dashboards.",
         ["Python", "SQL", "Excel", "Pandas", "Power BI", "Data Analysis"]),
        ("Python Developer", "TechNova", "Build backend web applications with Python and Flask.",
         ["Python", "Flask", "SQL", "MySQL", "Git", "HTML"]),
    ]
    for title, company, description, skills in jobs:
        db.run("INSERT INTO jobs (title, company, description) VALUES (%s, %s, %s)",
               (title, company, description))
        job_id = db.one("SELECT MAX(id) FROM jobs")
        for skill in skills:
            db.run("INSERT INTO job_skills (job_id, skill) VALUES (%s, %s)", (job_id, skill))
    return jobs