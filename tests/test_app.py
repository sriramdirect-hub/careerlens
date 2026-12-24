"""End-to-end tests of the website. They need the careerlens_test database."""
import io
import re

import pytest


def csrf_token(client, url="/login"):
    page = client.get(url).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)


def flash_text(client, url="/dashboard"):
    """All the messages shown at the top of a page, joined together."""
    return " | ".join(re.findall(r'class="flash">([^<]+)<', client.get(url).get_data(as_text=True)))


def resume_ids(client):
    return re.findall(r"/resume/(\d+)\"", client.get("/dashboard").get_data(as_text=True))


# ---------- accounts and login ----------

def test_register_login_and_logout(client, db):
    client.post("/register", data={"name": "Sam", "email": "Sam@Example.com", "password": "secret1"})
    assert db.one("SELECT email FROM users") == "sam@example.com"           # saved in lower case
    assert db.one("SELECT password_hash FROM users") != "secret1"            # never stored as typed
    client.post("/login", data={"email": "sam@example.com", "password": "secret1"})
    assert client.get("/dashboard").status_code == 200
    client.get("/logout")
    assert client.get("/dashboard").status_code == 302


def test_register_rejects_short_passwords_and_duplicate_emails(client, db):
    client.post("/register", data={"name": "A", "email": "a@example.com", "password": "123"})
    assert db.one("SELECT COUNT(*) FROM users") == 0
    client.post("/register", data={"name": "A", "email": "a@example.com", "password": "secret1"})
    client.post("/register", data={"name": "B", "email": "a@example.com", "password": "secret2"})
    assert db.one("SELECT COUNT(*) FROM users") == 1


def test_wrong_password_does_not_log_in(client, signup):
    signup(client)
    client.get("/logout")
    client.post("/login", data={"email": "user@example.com", "password": "wrong"})
    assert client.get("/dashboard").status_code == 302


@pytest.mark.parametrize("url", ["/dashboard", "/upload", "/roadmap", "/progress", "/account", "/admin/jobs"])
def test_pages_need_a_login(client, url):
    response = client.get(url)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_csrf_protection_blocks_forms_without_a_token(flask_app, client, db):
    flask_app.config["WTF_CSRF_ENABLED"] = True
    try:
        client.post("/register", data={"name": "A", "email": "a@example.com", "password": "secret1"})
        assert db.one("SELECT COUNT(*) FROM users") == 0
        token = csrf_token(client, "/register")
        client.post("/register", data={"name": "A", "email": "a@example.com", "password": "secret1",
                                       "csrf_token": token})
        assert db.one("SELECT COUNT(*) FROM users") == 1
    finally:
        flask_app.config["WTF_CSRF_ENABLED"] = False


# ---------- resumes ----------

def test_uploading_a_resume_saves_text_and_skills_but_not_the_file(client, signup, upload, db, flask_app):
    import os
    signup(client)
    folder = flask_app.config["UPLOAD_FOLDER"]
    before = set(os.listdir(folder))
    upload(client)
    assert db.one("SELECT COUNT(*) FROM resumes") == 1
    skills = {row[0] for row in db.run("SELECT skill FROM resume_skills")}
    assert {"Python", "SQL", "Flask", "Docker"} <= skills
    assert "Python" in db.one("SELECT extracted_text FROM resumes")
    assert set(os.listdir(folder)) == before            # the PDF itself was deleted


def test_a_damaged_pdf_does_not_crash_the_site(client, signup, db):
    signup(client)
    response = client.post("/upload", data={"resume": (io.BytesIO(b"%PDF-1.4 nope"), "broken.pdf")},
                           content_type="multipart/form-data")
    assert response.status_code == 302
    assert db.one("SELECT COUNT(*) FROM resume_skills") == 0


def test_only_pdf_files_are_accepted(client, signup, db):
    signup(client)
    client.post("/upload", data={"resume": (io.BytesIO(b"hello"), "notes.txt")},
                content_type="multipart/form-data")
    assert db.one("SELECT COUNT(*) FROM resumes") == 0


def test_a_user_cannot_open_someone_elses_resume(flask_app, client, signup, upload):
    signup(client)
    upload(client)
    rid = resume_ids(client)[0]
    other = flask_app.test_client()
    signup(other, name="Other", email="other@example.com")
    for path in ("", "/matches", "/check-job", "/interview"):
        response = other.get(f"/resume/{rid}{path}")
        assert response.status_code == 302 and response.headers["Location"].endswith("/dashboard")
    assert other.get(f"/resume/{rid}/report.pdf").status_code == 302


def test_deleting_a_resume_removes_its_skills(client, signup, upload, db):
    signup(client)
    upload(client)
    rid = resume_ids(client)[0]
    client.post(f"/resume/{rid}/delete")
    assert db.one("SELECT COUNT(*) FROM resumes") == 0
    assert db.one("SELECT COUNT(*) FROM resume_skills") == 0


# ---------- job matching ----------

def test_job_matches_page_lists_jobs_best_first(client, signup, upload, seed_jobs):
    signup(client)
    upload(client)
    rid = resume_ids(client)[0]
    html = client.get(f"/resume/{rid}/matches").get_data(as_text=True)
    titles = re.findall(r"<h3>([^<]+)</h3>\s*<span class=\"muted\">[^<]*</span>\s*</div>\s*</div>\s*<p class=\"muted job-stats\"", html)
    assert titles[0] == "Python Developer"
    assert set(titles) == {"Python Developer", "Data Analyst", "DevOps Engineer", "Frontend Developer"}
    assert 'id="jobSearch"' in html                       # search and filter toolbar is there


def test_marking_a_skill_as_learned_raises_the_matches(client, signup, upload, seed_jobs, db):
    signup(client)
    upload(client, lines=["Alex", "Skills", "Python"])
    rid = resume_ids(client)[0]

    def percent_for(title):
        html = client.get(f"/resume/{rid}/matches").get_data(as_text=True)
        return int(re.search(re.escape(title) + r"</h3>.*?(\d+)%</span>", html, re.S).group(1))

    before = percent_for("Data Analyst")
    client.post("/skills/learned", data={"skill": "SQL"})
    client.post("/skills/learned", data={"skill": "Excel"})
    assert percent_for("Data Analyst") > before
    assert db.one("SELECT COUNT(*) FROM user_skills") == 2
    client.post("/skills/learned/remove", data={"skill": "SQL"})
    assert db.one("SELECT COUNT(*) FROM user_skills") == 1


def test_unknown_skills_cannot_be_marked_as_learned(client, signup, db):
    signup(client)
    client.post("/skills/learned", data={"skill": "Underwater Basket Weaving"})
    assert db.one("SELECT COUNT(*) FROM user_skills") == 0


def test_checking_a_pasted_job_posting(client, signup, upload):
    signup(client)
    upload(client)
    rid = resume_ids(client)[0]
    posting = ("We are hiring a Backend Developer. You will build APIs using Python and Flask, "
               "work with SQL and Kubernetes, and use Git daily. Strong communication skills required.")
    html = client.post(f"/resume/{rid}/check-job", data={"title": "Backend", "description": posting}).get_data(as_text=True)
    assert "ATS keyword check" in html
    assert "Kubernetes" in html                       # the skill missing from the resume
    too_short = client.post(f"/resume/{rid}/check-job", data={"title": "", "description": "hi"}).get_data(as_text=True)
    assert "ATS keyword check" not in too_short


# ---------- other pages ----------

def test_dashboard_summary_before_and_after_a_resume(client, signup, upload, seed_jobs):
    signup(client)
    assert "Get started" in client.get("/dashboard").get_data(as_text=True)
    upload(client)
    html = client.get("/dashboard").get_data(as_text=True)
    assert "Best job match" in html and "Your next step" in html and "Python Developer" in html


def test_roadmap_follows_the_selected_resume(client, signup, upload):
    signup(client)
    upload(client, lines=["Skills", "Linux, Git, Python, Docker, AWS, Kubernetes, Azure, Agile"], name="devops.pdf")
    upload(client, lines=["Skills", "HTML, CSS"], name="web.pdf")
    ids = sorted(resume_ids(client), key=int)
    devops_id, web_id = ids[0], ids[1]

    def devops_progress(resume_id):
        html = client.get(f"/roadmap/devops-engineer?resume={resume_id}").get_data(as_text=True)
        return int(re.search(r'(\d+)%</span>', html).group(1))

    assert devops_progress(devops_id) == 100
    assert devops_progress(web_id) < 50
    html = client.get("/roadmap?resume=999999").get_data(as_text=True)      # unknown id falls back safely
    assert 'selected>' in html


def test_progress_and_interview_pages_work(client, signup, upload, seed_jobs):
    signup(client)
    assert "Nothing to show yet" in client.get("/progress").get_data(as_text=True)
    upload(client)
    upload(client, lines=["Skills", "Python"], name="second.pdf")
    html = client.get("/progress").get_data(as_text=True)
    assert "Resume score" in html and html.count("<tr>") >= 3
    rid = resume_ids(client)[0]
    interview = client.get(f"/resume/{rid}/interview").get_data(as_text=True)
    assert "Practice mode" in interview and "General questions" in interview
    assert "Show answer" in interview and 'class="answer"' in interview     # model answers are on the page


def test_the_pdf_report_downloads(client, signup, upload, seed_jobs):
    signup(client)
    upload(client)
    rid = resume_ids(client)[0]
    response = client.get(f"/resume/{rid}/report.pdf")
    assert response.status_code == 200
    assert response.mimetype == "application/pdf"
    assert response.data.startswith(b"%PDF")


def test_friendly_404_page_and_privacy_page(client):
    response = client.get("/this-page-does-not-exist")
    assert response.status_code == 404
    assert "Page not found" in response.get_data(as_text=True)
    privacy = client.get("/privacy")
    assert privacy.status_code == 200 and "PDF files" in privacy.get_data(as_text=True)


# ---------- account settings ----------

def test_changing_name_and_password(flask_app, client, signup, db):
    signup(client)
    client.post("/account/profile", data={"name": "  Patricia  "})
    assert db.one("SELECT name FROM users") == "Patricia"
    client.post("/account/password", data={"current": "wrong", "new": "newpass1", "confirm": "newpass1"})
    assert "current password is not correct" in flash_text(client, "/account")
    client.post("/account/password", data={"current": "secret1", "new": "newpass1", "confirm": "newpass1"})
    other = flask_app.test_client()
    other.post("/login", data={"email": "user@example.com", "password": "secret1"})
    assert other.get("/dashboard").status_code == 302            # the old password stopped working
    other.post("/login", data={"email": "user@example.com", "password": "newpass1"})
    assert other.get("/dashboard").status_code == 200


def test_deleting_an_account_removes_all_of_its_data(client, signup, upload, db):
    signup(client)
    upload(client)
    client.post("/skills/learned", data={"skill": "Git"})
    client.post("/account/delete", data={"password": "secret1", "confirm": "delete"})
    assert db.one("SELECT COUNT(*) FROM users") == 1              # lower-case confirmation is not enough
    client.post("/account/delete", data={"password": "wrong", "confirm": "DELETE"})
    assert db.one("SELECT COUNT(*) FROM users") == 1
    client.post("/account/delete", data={"password": "secret1", "confirm": "DELETE"})
    for table in ("users", "resumes", "resume_skills", "user_skills"):
        assert db.one(f"SELECT COUNT(*) FROM {table}") == 0, table


# ---------- password reset ----------

def test_password_reset_link_works_once(flask_app, client, signup, db, monkeypatch):
    import features.password_reset as reset
    sent = []
    monkeypatch.setattr(reset, "_send_reset_email", lambda to, name, link: sent.append((to, link)))
    signup(client)
    client.get("/logout")

    client.post("/forgot-password", data={"email": "nobody@example.com"})
    assert sent == []                                              # unknown emails get no message
    client.post("/forgot-password", data={"email": "USER@example.com"})
    assert len(sent) == 1
    link = sent[0][1]
    token = link.rsplit("/", 1)[1]
    assert db.one("SELECT token_hash FROM password_resets") != token  # stored scrambled

    path = "/reset-password/" + token
    client.post(path, data={"password": "brandnew1", "confirm": "brandnew1"})
    other = flask_app.test_client()
    other.post("/login", data={"email": "user@example.com", "password": "brandnew1"})
    assert other.get("/dashboard").status_code == 200
    assert client.get(path).status_code == 302                     # the link only works once


def test_expired_and_fake_reset_links_are_refused(client, signup, db, monkeypatch):
    import features.password_reset as reset
    sent = []
    monkeypatch.setattr(reset, "_send_reset_email", lambda to, name, link: sent.append(link))
    signup(client)
    client.get("/logout")
    client.post("/forgot-password", data={"email": "user@example.com"})
    token = sent[0].rsplit("/", 1)[1]
    db.run("UPDATE password_resets SET expires_at = NOW() - INTERVAL 1 MINUTE")
    assert client.get("/reset-password/" + token).status_code == 302
    assert client.get("/reset-password/not-a-real-token").status_code == 302


# ---------- admin ----------

def make_admin(db, client, email="user@example.com", password="secret1"):
    db.run("UPDATE users SET is_admin = 1 WHERE email = %s", (email,))
    client.get("/logout")
    client.post("/login", data={"email": email, "password": password})


def test_normal_users_cannot_use_the_admin_pages(client, signup):
    signup(client)
    response = client.get("/admin/jobs")
    assert response.status_code == 302 and response.headers["Location"].endswith("/dashboard")


def test_admin_can_add_and_delete_jobs(client, signup, db):
    signup(client)
    make_admin(db, client)
    client.post("/admin/jobs/add", data={"title": "Tester", "company": "Acme", "description": "Test things",
                                         "skills": ["Python", "Testing", "Not A Skill"]})
    assert db.one("SELECT COUNT(*) FROM jobs") == 1
    assert {r[0] for r in db.run("SELECT skill FROM job_skills")} == {"Python", "Testing"}
    client.post("/admin/jobs/add", data={"title": "", "skills": ["Python"]})      # no title: rejected
    assert db.one("SELECT COUNT(*) FROM jobs") == 1
    job_id = db.one("SELECT id FROM jobs")
    client.post(f"/admin/jobs/{job_id}/delete")
    assert db.one("SELECT COUNT(*) FROM jobs") == 0 and db.one("SELECT COUNT(*) FROM job_skills") == 0


def test_admin_csv_import_skips_bad_rows_and_duplicates(client, signup, db):
    signup(client)
    make_admin(db, client)
    csv_text = ("title,company,description,skills\n"
                "Python Dev,Acme,Build things,Python; SQL; Git\n"
                "Ghost,Acme,Nothing,Underwater Basket Weaving\n"
                ",Acme,No title,Python\n"
                "Web Dev,Beta,Sites,JS; HTML; CSS\n")

    def do_import():
        return client.post("/admin/jobs/import", data={"csv_file": (io.BytesIO(csv_text.encode()), "jobs.csv")},
                           content_type="multipart/form-data").get_data(as_text=True)

    html = do_import()
    assert "<strong>2</strong> job" in html and "<strong>2</strong> skipped" in html
    assert {r[0] for r in db.run("SELECT skill FROM job_skills")} >= {"JavaScript", "HTML", "CSS"}   # JS became JavaScript
    html = do_import()                                                         # same file again
    assert "<strong>0</strong> job" in html
    assert db.one("SELECT COUNT(*) FROM jobs") == 2
    wrong = client.post("/admin/jobs/import", data={"csv_file": (io.BytesIO(b"name,stuff\na,b\n"), "x.csv")},
                        content_type="multipart/form-data").get_data(as_text=True)
    assert "needs the columns" in wrong