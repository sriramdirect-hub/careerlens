# CareerLens

**An AI-powered resume analyzer and job matcher.** Upload a resume, see which skills it shows, find how well it matches real job requirements, and get a clear plan for the skills to learn next.

Built with Flask, MySQL, spaCy and scikit-learn.

> **Live demo:** _add your link here after deployment_

## Screenshots

| Dashboard | Resume score |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Resume score](docs/screenshots/resume.png) |

| Job matches and charts | Check any job posting |
|---|---|
| ![Matches](docs/screenshots/matches.png) | ![Check a job](docs/screenshots/check-job.png) |

| Career roadmap | PDF report |
|---|---|
| ![Roadmap](docs/screenshots/roadmap.png) | ![Report](docs/screenshots/report.png) |

| Progress tracking | Interview prep |
|---|---|
| ![Progress](docs/screenshots/progress.png) | ![Interview prep](docs/screenshots/interview.png) |

## Features

- **Resume upload and parsing:** extracts text from PDF resumes and detects 60+ skills, including different spellings such as `JS`, `nodejs`, `Postgres`, `sklearn` and `MS Excel`.
- **Job matching:** scores every job from 0 to 100% and shows the skills you have and the skills you are missing.
- **Skill gap analysis:** shows which missing skills matter most across all jobs, with tutorial and free-course links.
- **Check any job posting:** paste a job description from any website and compare it with your resume.
- **Resume score:** rates a resume out of 100 and gives specific tips, such as adding a LinkedIn link or measurable results.
- **Progress tracking:** mark skills as learned and watch your match scores rise.
- **Career roadmaps:** ordered learning paths for 8 roles, with a progress bar for each.
- **Interview prep:** questions based on your skills, each with a model answer, plus a random-question practice mode.
- **Charts:** match overview and skill-gap charts built with Chart.js.
- **PDF report:** download your score, skills, top matches and learning plan.
- **Admin tools:** add, delete and bulk-import jobs from a CSV file.
- **Accounts and security:** registration and login with hashed passwords, CSRF protection on every form, and password reset by email with one-time links that expire after 30 minutes.

## How the matching works

1. **Skill extraction:** spaCy's `PhraseMatcher` finds known skills and their aliases in the resume text.
2. **Skills match (70%):** the share of a job's required skills that appear in the resume and in the skills you marked as learned.
3. **Text similarity (30%):** a scikit-learn TF-IDF vector comparison between the resume text and the job's title, description and skills.
4. **Final score:** `0.7 x skills match + 0.3 x text similarity`, sorted from best to worst.
5. **Recommendations:** the missing skills that appear in the most jobs rank highest.

## Tech stack

| Area | Tools |
|---|---|
| Backend | Python, Flask |
| Database | MySQL |
| NLP and ML | spaCy, scikit-learn |
| PDF | PyPDF2 (reading), ReportLab (report) |
| Frontend | HTML, CSS, Jinja templates, Chart.js |
| Security | Werkzeug password hashing, Flask-WTF (CSRF), hashed reset tokens |

## Project structure

```
CareerLens/
├── app.py                  # main routes: auth, resumes, matching
├── config.py               # settings read from .env
├── features/               # self-registering feature modules
│   ├── job_check.py        # check a pasted job posting
│   ├── job_import.py       # admin CSV import
│   ├── roadmap.py          # career roadmaps
│   ├── report.py           # PDF report
│   ├── password_reset.py   # forgot / reset password
│   └── security.py         # CSRF protection
├── modules/
│   ├── resume_parser/      # PDF text extraction
│   ├── skill_extractor/    # spaCy skill detection
│   ├── job_matcher/        # scoring
│   └── recommendation/     # skill gaps, resume feedback, roadmaps
├── utils/                  # database and login helpers
├── templates/              # HTML pages
├── static/                 # CSS
└── database/schema.sql     # database tables
```

## Run it on your computer

You need Python 3.10 or newer (tested on 3.13) and MySQL 8.

```bash
# 1. Get the code
git clone https://github.com/sriramdirect-hub/careerlens.git
cd careerlens

# 2. Create and activate a virtual environment (Windows)
python -m venv venv
venv\Scripts\activate

# 3. Install the libraries
pip install -r requirements.txt
```

**4. Create the database.** In MySQL, create an empty database called `careerlens`, select it, and run `database/schema.sql`.

**5. Create a `.env` file** in the project folder:

```
SECRET_KEY=put-a-long-random-string-here
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=careerlens
```

Create a strong `SECRET_KEY` with `python -c "import secrets; print(secrets.token_hex(32))"`.

**6. Start the app:**

```bash
python app.py
```

Open http://127.0.0.1:5000, register an account, and upload a PDF resume.

**7. Become an admin** (to add and import jobs). After registering, run this in MySQL, then log out and in again:

```sql
UPDATE users SET is_admin = 1 WHERE email = 'you@example.com';
```

Then open **Import Jobs** in the navigation bar and upload a CSV with the columns `title`, `company`, `description` and `skills` (separate skills with semicolons). A sample file can be downloaded from that page.

### Optional: password reset emails

Without email settings, the reset link is printed in the terminal. To send real emails through Gmail, turn on 2-Step Verification, create an [app password](https://myaccount.google.com/apppasswords), and add this to `.env`:

```
MAIL_USERNAME=yourapp@gmail.com
MAIL_PASSWORD=your-16-letter-app-password
```

Other SMTP services also work through `MAIL_SERVER`, `MAIL_PORT` and `MAIL_FROM`.

## Tests

Tests use a separate `careerlens_test` database and run automatically on GitHub Actions.

```bash
pip install -r requirements-dev.txt
pytest
```

## Environment variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | signs sessions and form tokens |
| `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | MySQL connection |
| `MAIL_USERNAME`, `MAIL_PASSWORD` | email sending (optional) |
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_FROM` | other email providers (optional) |
| `APP_BASE_URL` | public web address used in reset emails (optional) |

## What I learned

- Building a complete Flask application with authentication, file uploads and an admin area.
- Designing a relational database and writing SQL with parameterized queries.
- Using NLP (spaCy) and TF-IDF similarity (scikit-learn) on real text.
- Web security basics: password hashing, CSRF tokens, expiring one-time reset links and rate limiting.
- Testing features end to end and organising code into small, self-contained modules.

## Ideas for the future

- AI-written resume feedback
- Real job listings from a jobs API
- More skills and roles in the roadmaps
- Deploying a live demo

## Author

Built by **Sriram C.**, B.Sc. Information Technology student.
[GitHub](https://github.com/sriramdirect-hub) · [LinkedIn](https://www.linkedin.com/in/sriram-dev-7b4024457)