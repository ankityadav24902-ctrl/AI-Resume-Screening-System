"""Canonical skill catalogue with synonyms, word-boundary matching, and implicit skills."""

from __future__ import annotations

import re

SKILL_ALIASES: dict[str, list[str]] = {
    "python": ["python3", "py", "django", "flask", "fastapi"],
    "java": ["core java", "j2ee", "spring", "spring boot", "hibernate"],
    "javascript": ["js", "es6", "ecmascript", "typescript", "ts"],
    "react": ["reactjs", "react.js", "next.js", "nextjs"],
    "node.js": ["nodejs", "node", "express", "express.js"],
    "sql": ["mysql", "postgresql", "postgres", "rdbms", "t-sql"],
    "mongodb": ["mongo", "nosql"],
    "html": ["html5", "markup"],
    "css": ["css3", "sass", "scss", "tailwind"],
    "machine learning": ["ml", "supervised learning", "unsupervised learning"],
    "deep learning": ["dl", "neural networks", "cnn", "rnn", "lstm"],
    "nlp": ["natural language processing", "text mining", "spacy", "nltk"],
    "computer vision": ["cv", "opencv", "image processing"],
    "tensorflow": ["keras", "tf"],
    "pytorch": ["torch"],
    "scikit-learn": ["sklearn", "scikit learn"],
    "pandas": ["dataframes"],
    "numpy": ["numerical python"],
    "data analysis": ["data analytics", "eda", "exploratory data analysis"],
    "data science": ["data scientist"],
    "statistics": ["probability", "hypothesis testing"],
    "power bi": ["powerbi", "dashboard"],
    "tableau": ["data visualization", "viz"],
    "excel": ["ms excel", "spreadsheet", "vlookup"],
    "aws": ["amazon web services", "s3", "ec2", "lambda"],
    "azure": ["microsoft azure"],
    "docker": ["containers", "containerization"],
    "kubernetes": ["k8s", "orchestration"],
    "devops": ["ci/cd", "jenkins", "github actions"],
    "git": ["github", "gitlab", "version control"],
    "linux": ["unix", "bash", "shell"],
    "c++": ["cpp", "c plus plus"],
    "c": ["c language"],
    "php": ["laravel"],
    "android": ["kotlin", "java android"],
    "flutter": ["dart"],
    "ui/ux": ["figma", "adobe xd", "user experience", "wireframe"],
    "communication": ["soft skills", "presentation", "verbal"],
    "project management": ["agile", "scrum", "jira"],
    "cybersecurity": ["ethical hacking", "network security"],
    "networking": ["ccna", "tcp/ip", "osi"],
    "cloud computing": ["iaas", "paas", "saas"],
    "big data": ["hadoop", "spark", "hive"],
    "r": ["rstudio"],
    "matlab": ["octave"],
    "auto cad": ["autocad", "cad"],
    "solidworks": ["cad design"],
    "plc": ["scada", "industrial automation"],
    "digital marketing": ["seo", "sem", "google ads", "social media marketing"],
    "content writing": ["copywriting", "blogging"],
    "accounting": ["tally", "gst", "bookkeeping"],
    "finance": ["financial analysis", "valuation"],
    "hr": ["human resources", "recruitment", "talent acquisition"],
    "sales": ["business development", "bdm"],
    "customer support": ["bpo", "voice process"],
}

RELATED_SKILLS: dict[str, list[str]] = {
    "python": ["pandas", "numpy", "sql", "git"],
    "machine learning": ["python", "scikit-learn", "statistics", "pandas"],
    "deep learning": ["python", "tensorflow", "pytorch", "machine learning"],
    "nlp": ["python", "machine learning", "scikit-learn"],
    "data analysis": ["sql", "excel", "python", "power bi"],
    "react": ["javascript", "html", "css"],
    "node.js": ["javascript", "sql"],
    "aws": ["linux", "docker", "python"],
    "docker": ["linux", "git", "devops"],
    "java": ["sql", "git"],
}

CANONICAL_SKILLS = sorted(SKILL_ALIASES.keys())


def normalize_token(text: str) -> str:
    return " ".join((text or "").lower().replace("/", " ").replace("-", " ").split())


def _contains(needle: str, blob: str) -> bool:
    n = normalize_token(needle)
    if not n:
        return False
    return re.search(rf"(^|\s){re.escape(n)}(\s|$)", blob) is not None


def extract_skills(text: str) -> list[str]:
    blob = normalize_token(text)
    found: set[str] = set()
    for canonical, aliases in SKILL_ALIASES.items():
        needles = [canonical, *aliases]
        if any(_contains(n, blob) for n in needles):
            found.add(canonical)
    return sorted(found)


def infer_implicit_skills(explicit: list[str]) -> list[str]:
    """Gugnani-style implicit skills: infer neighbours from a skill graph."""
    have = {normalize_token(s) for s in explicit}
    extra: set[str] = set()
    for skill in list(have):
        for related in RELATED_SKILLS.get(skill, []):
            if related not in have:
                extra.add(related)
    return sorted(extra)


def expand_skills_text(skills: list[str] | str) -> str:
    if isinstance(skills, str):
        items = [s.strip() for s in skills.split(",") if s.strip()]
    else:
        items = skills
    expanded = []
    for skill in items:
        key = normalize_token(skill)
        expanded.append(skill)
        for canonical, aliases in SKILL_ALIASES.items():
            if key == canonical or key in [normalize_token(a) for a in aliases]:
                expanded.extend([canonical, *aliases])
    return " ".join(expanded)


def skill_gap(candidate_skills: list[str], job_skills: list[str]) -> dict:
    cand = {normalize_token(s) for s in candidate_skills}
    required = [normalize_token(s) for s in job_skills if s]
    matched = [s for s in required if s in cand]
    missing = [s for s in required if s not in cand]
    coverage = (len(matched) / len(required) * 100) if required else 0
    return {
        "matched": matched,
        "missing": missing,
        "coverage": round(coverage, 1),
        "required_count": len(required),
    }
