import re
from urllib.parse import quote_plus


def _learn_links(skill):
    """Search links that help the user start learning a skill."""
    q = quote_plus(skill)
    return {
        "video": f"https://www.youtube.com/results?search_query=learn+{q}+for+beginners",
        "course": f"https://www.google.com/search?q=free+{q}+course+for+beginners",
    }


def recommend_skills(results, limit=5):
    """results: the job match list from match_jobs().
    Returns the missing skills that appear in the most jobs."""
    counts = {}

    for job in results:
        for skill in job["missing"]:
            if skill not in counts:
                counts[skill] = {"skill": skill, "count": 0, "jobs": []}
                counts[skill].update(_learn_links(skill))
            counts[skill]["count"] += 1
            counts[skill]["jobs"].append(job["title"])

    recommendations = sorted(
        counts.values(), key=lambda e: (-e["count"], e["skill"])
    )
    return recommendations[:limit]


# ---------- Resume feedback ----------

# (label, points, tip shown when the check fails)
_CHECKS = [
    ("Email address", 10, "Add a professional email address at the top."),
    ("Phone number", 5, "Add a phone number so recruiters can call you."),
    ("LinkedIn or GitHub link", 10, "Add your LinkedIn or GitHub profile link."),
    ("Summary section", 10, "Add a 2-3 line summary about who you are and what you want."),
    ("Skills section", 10, "Add a clear Skills section listing your tools and technologies."),
    ("Experience or internship", 15, "Add experience, internships or volunteer work."),
    ("Projects section", 15, "Add 2-3 projects and say which technologies you used."),
    ("Education section", 10, "Add your education: degree, college and year."),
    ("Measurable results", 10, "Add numbers that show impact, like 'reduced load time by 30%'."),
    ("Good length", 5, "Aim for roughly 150 to 900 words: not too short, not too long."),
]


def _passes(label, text, lower):
    if label == "Email address":
        return re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text) is not None
    if label == "Phone number":
        return re.search(r"\+?\d(?:[\s().-]*\d){9,}", text) is not None
    if label == "LinkedIn or GitHub link":
        return "linkedin.com" in lower or "github.com" in lower
    if label == "Summary section":
        return re.search(r"\b(summary|objective|profile|about me)\b", lower) is not None
    if label == "Skills section":
        return re.search(r"\bskills\b", lower) is not None
    if label == "Experience or internship":
        return re.search(r"\b(experience|internship|work history|employment)\b", lower) is not None
    if label == "Projects section":
        return re.search(r"\bprojects?\b", lower) is not None
    if label == "Education section":
        return re.search(r"\b(education|university|college|degree|b\.?tech|b\.?e\.?)\b", lower) is not None
    if label == "Measurable results":
        return re.search(
            r"\d+(\.\d+)?\s?%|\b\d{1,3}(,\d{3})*\+?\s+"
            r"(users|customers|students|clients|requests|projects|services|members|engineers|records)\b",
            lower,
        ) is not None
    if label == "Good length":
        return 150 <= len(text.split()) <= 900
    return False


def analyze_resume(text):
    """Returns {'score': 0-100, 'checks': [{'label', 'ok', 'tip'}]}."""
    text = text or ""
    lower = text.lower()
    score = 0
    checks = []
    for label, points, tip in _CHECKS:
        ok = _passes(label, text, lower)
        if ok:
            score += points
        checks.append({"label": label, "ok": ok, "tip": tip})
    return {"score": score, "checks": checks}