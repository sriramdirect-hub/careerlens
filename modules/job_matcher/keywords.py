import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from modules.skill_extractor.extractor import extract_skills
from modules.skill_extractor.skills import SKILLS

# Words that appear in almost every job posting and say nothing about the job
GENERIC_WORDS = {
    "experience", "experienced", "work", "working", "works", "team", "teams", "ability", "able",
    "strong", "years", "year", "will", "role", "roles", "responsibilities", "responsibility",
    "requirements", "required", "require", "preferred", "skills", "skill", "knowledge",
    "looking", "join", "company", "opportunity", "candidate", "candidates", "must", "including",
    "include", "includes", "etc", "related", "using", "use", "used", "well", "good", "great",
    "excellent", "across", "new", "help", "helps", "make", "need", "needs", "seek", "seeking",
    "position", "job", "plus", "bonus", "environment", "fast", "paced", "degree", "bachelor",
    "bachelors", "minimum", "least", "day", "also", "like", "within", "high", "quality",
    "responsible", "hiring", "ideal", "proven", "demonstrated", "understanding", "familiarity",
    "solid", "passion", "passionate", "growing", "growth", "business", "projects", "project",
    "matter", "matters", "lot", "lots", "various", "multiple", "support", "ensure", "provide", "participate", "daily",
    # everyday verbs
    "build", "builds", "building", "built", "design", "designing", "write", "writing", "create",
    "creating", "maintain", "maintaining", "manage", "managing", "implement", "implementing",
    "collaborate", "contribute", "deliver", "improve", "develop", "developing", "perform", "drive",
}

_WORD_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9+#.\-]*")
MAX_WORDS = 12


def _normalize(word):
    """Lowercase and remove simple endings, so 'APIs' matches 'API'."""
    word = word.lower().strip(".-")
    if len(word) > 3 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    if len(word) > 6 and word.endswith("ing"):   # monitoring -> monitor
        word = word[:-3]
    return word


def _tokens(text):
    return [t.strip(".-") for t in _WORD_RE.findall(text or "") if t.strip(".-")]


def ats_check(resume_text, job_text):
    """Compare the wording of a resume with a job posting.

    Returns a dict with the important keywords of the posting, which of them
    appear in the resume, and a coverage percentage."""
    job_text = job_text or ""
    resume_text = resume_text or ""

    resume_skills = set(extract_skills(resume_text))
    resume_words = {_normalize(t) for t in _tokens(resume_text)}

    # 1. Skills named in the posting (aliases like "JS" count too)
    job_skills = extract_skills(job_text)
    keywords = [{"keyword": s, "found": s in resume_skills, "kind": "skill"} for s in job_skills]

    # 2. The posting's most repeated plain words, skipping skill names and filler
    skill_words = {_normalize(w) for s in SKILLS for w in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.\-]*", s)}
    counts, first_seen = {}, {}
    for position, token in enumerate(_tokens(job_text)):
        word = _normalize(token)
        if (len(word) < 4 or word in ENGLISH_STOP_WORDS or word in GENERIC_WORDS
                or _normalize(token) in skill_words or token.lower() in GENERIC_WORDS
                or token.lower() in ENGLISH_STOP_WORDS):
            continue
        counts[word] = counts.get(word, 0) + 1
        first_seen.setdefault(word, position)
    top = sorted(counts, key=lambda w: (-counts[w], first_seen[w]))[:MAX_WORDS]
    for word in top:
        keywords.append({"keyword": word, "found": word in resume_words, "kind": "word"})

    total = len(keywords)
    found = [k["keyword"] for k in keywords if k["found"]]
    missing = [k["keyword"] for k in keywords if not k["found"]]
    return {
        "total": total,
        "found": found,
        "missing": missing,
        "coverage": round(len(found) / total * 100) if total else 0,
        "keywords": keywords,
    }