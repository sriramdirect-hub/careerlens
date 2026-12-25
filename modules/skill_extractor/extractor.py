import re
from modules.skill_extractor.skills import SKILLS

# Other ways people write a skill -> the official name in SKILLS
ALIASES = {
    "js": "JavaScript",
    "ecmascript": "JavaScript",
    "ts": "TypeScript",
    "nodejs": "Node.js",
    "node js": "Node.js",
    "reactjs": "React",
    "react js": "React",
    "react.js": "React",
    "angularjs": "Angular",
    "postgres": "PostgreSQL",
    "mongo": "MongoDB",
    "mongo db": "MongoDB",
    "my sql": "MySQL",
    "scikit learn": "Scikit-learn",
    "sklearn": "Scikit-learn",
    "tensor flow": "TensorFlow",
    "py torch": "PyTorch",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "natural language processing": "NLP",
    "object oriented programming": "OOP",
    "object-oriented programming": "OOP",
    "object oriented": "OOP",
    "rest apis": "REST API",
    "restful api": "REST API",
    "restful apis": "REST API",
    "rest api's": "REST API",
    "power-bi": "Power BI",
    "powerbi": "Power BI",
    "ms excel": "Excel",
    "microsoft excel": "Excel",
    "amazon web services": "AWS",
    "microsoft azure": "Azure",
    "vscode": "VS Code",
    "visual studio code": "VS Code",
    "k8s": "Kubernetes",
    "problem-solving": "Problem Solving",
    "team work": "Teamwork",
    "team-work": "Teamwork",
    "data analytics": "Data Analysis",
    "analysing data": "Data Analysis",
    "analyzing data": "Data Analysis",
    "unit testing": "Testing",
    "test automation": "Testing",
    "software testing": "Testing",
    "scrum": "Agile",
    "springboot": "Spring Boot",
    "spring-boot": "Spring Boot",
    "github actions": "GitHub",
    "expressjs": "Express.js",
    "cyber security": "Cybersecurity",
    "computer networks": "Networking",
}

try:
    import spacy
    from spacy.matcher import PhraseMatcher

    _nlp = spacy.blank("en")  # only the tokenizer is needed here
    _matcher = PhraseMatcher(_nlp.vocab, attr="LOWER")
    for _skill in SKILLS:
        _matcher.add(_skill, [_nlp.make_doc(_skill)])
    for _alias, _skill in ALIASES.items():
        _matcher.add(_skill, [_nlp.make_doc(_alias)])
    _USE_SPACY = True
except Exception:  # spaCy missing or broken: fall back to the simple method
    _USE_SPACY = False


def _extract_with_regex(text):
    text_lower = text.lower()
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9+#])" + re.escape(skill.lower()) + r"(?![a-z0-9+#])"
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def _extract_with_spacy(text):
    doc = _nlp.make_doc(text)
    found = set()
    for match_id, start, end in _matcher(doc):
        skill = _nlp.vocab.strings[match_id]
        # spaCy splits "C#" into "C" and "#", so don't count "C" in that case
        if skill == "C" and end < len(doc) and doc[end].text == "#":
            continue
        found.add(skill)
    return [s for s in SKILLS if s in found]


# Skills whose names are also everyday words need a closer look
AMBIGUOUS = {
    "C": r"(?<![\w+#.])(?<![Gg]rade )(?<![Ss]ection )(?<![Cc]lass )C(?![\w+#])",
    "Swift": r"\bSwift\b(?!\s+(?:delivery|response|action|service))",
    "Excel": r"(?i:\b(?:ms|microsoft)\s+excel\b)|\b(?:Excel|EXCEL)\b(?!\s+at\b)",
}


def extract_skills(text):
    if not text:
        return []
    found = _extract_with_spacy(text) if _USE_SPACY else _extract_with_regex(text)
    return [s for s in found if s not in AMBIGUOUS or re.search(AMBIGUOUS[s], text)]