def load_jobs_with_skills(cur):
    """Load every job and its skills with just two queries, which is much
    faster than one query per job when the database is on another server.
    The cursor must be created with dictionary=True."""
    cur.execute("SELECT id, title, company, description FROM jobs")
    jobs = cur.fetchall()

    skills_by_job = {job["id"]: [] for job in jobs}
    cur.execute("SELECT job_id, skill FROM job_skills ORDER BY id")
    for row in cur.fetchall():
        if row["job_id"] in skills_by_job:
            skills_by_job[row["job_id"]].append(row["skill"])

    for job in jobs:
        job["skills"] = skills_by_job[job["id"]]
    return jobs