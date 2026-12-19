from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILL_WEIGHT = 0.7       # how much the skill match counts
SIMILARITY_WEIGHT = 0.3  # how much the text similarity counts
FULL_SIMILARITY = 0.30   # a similarity of 0.30 or more counts as 100%


def _text_similarities(resume_text, job_texts):
    """TF-IDF cosine similarity between the resume and each job text."""
    if not resume_text or not resume_text.strip() or not job_texts:
        return [0.0] * len(job_texts)
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([resume_text] + job_texts)
        return list(cosine_similarity(matrix[0:1], matrix[1:])[0])
    except ValueError:
        return [0.0] * len(job_texts)


def match_jobs(resume_skills, jobs, resume_text=""):
    """resume_skills: list of skill names.
    jobs: list of dicts with 'id', 'title', 'company', 'description', 'skills'.
    resume_text: the full text of the resume."""
    have = {s.lower() for s in resume_skills}

    job_texts = [
        " ".join([
            job["title"] or "",
            job.get("description") or "",
            " ".join(job["skills"]),
        ])
        for job in jobs
    ]
    sims = _text_similarities(resume_text, job_texts)

    results = []
    for job, sim in zip(jobs, sims):
        required = job["skills"]
        matched = [s for s in required if s.lower() in have]
        missing = [s for s in required if s.lower() not in have]

        skill_percent = round(len(matched) / len(required) * 100) if required else 0
        similarity_percent = min(100, round(float(sim) / FULL_SIMILARITY * 100))
        if required:
            overall = round(
                SKILL_WEIGHT * skill_percent + SIMILARITY_WEIGHT * similarity_percent
            )
        else:
            overall = 0

        results.append({
            "id": job["id"],
            "title": job["title"],
            "company": job["company"],
            "percent": overall,
            "skill_percent": skill_percent,
            "similarity_percent": similarity_percent,
            "matched": matched,
            "missing": missing,
        })

    results.sort(key=lambda r: r["percent"], reverse=True)
    return results