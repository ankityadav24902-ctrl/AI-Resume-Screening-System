from __future__ import annotations

import re
from pathlib import Path

from pypdf import PdfReader
from docx import Document

from jrs.skills import extract_skills, infer_implicit_skills


def allowed_file(filename: str, allowed: set[str]) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed


def extract_text_from_file(path: str | Path) -> str:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    if suffix == ".docx":
        doc = Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs)
    if suffix == ".txt":
        return path.read_text(encoding="utf-8", errors="ignore")
    raise ValueError("Unsupported resume format. Upload PDF, DOCX, or TXT.")


def parse_resume(text: str) -> dict:
    years = _experience_years(text)
    education = _education(text)
    skills = extract_skills(text)
    implicit = infer_implicit_skills(skills)
    sections = _sections(text)
    return {
        "text": text.strip(),
        "skills": skills,
        "implicit_skills": implicit,
        "experience_years": years,
        "education": education,
        "email": _first_match(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text),
        "phone": _first_match(r"(?:\+91[\s-]?)?[6-9]\d{9}", text),
        "projects": _bullet_block(sections.get("projects", "")),
        "certifications": _bullet_block(sections.get("certifications", "") or sections.get("certificates", "")),
        "summary": (sections.get("objective") or sections.get("summary") or text[:280]).strip(),
        "ats": _ats_hygiene(text, skills, education),
    }


def _sections(text: str) -> dict[str, str]:
    pattern = r"(?im)^(objective|summary|skills|technical skills|projects|experience|education|certifications|certificates|achievements)\s*:?\s*$"
    parts = re.split(pattern, text)
    mapped: dict[str, str] = {}
    if len(parts) == 1:
        return mapped
    # split keeps delimiters: [pre, h1, body1, h2, body2, ...]
    i = 1
    while i + 1 < len(parts):
        mapped[parts[i].strip().lower()] = parts[i + 1].strip()
        i += 2
    return mapped


def _bullet_block(block: str, limit: int = 6) -> list[str]:
    if not block:
        return []
    lines = []
    for raw in block.splitlines():
        line = re.sub(r"^[\-\*\u2022\d\.\)\s]+", "", raw).strip()
        if len(line) > 12:
            lines.append(line[:180])
        if len(lines) >= limit:
            break
    return lines


def _ats_hygiene(text: str, skills: list[str], education: str) -> dict:
    lower = text.lower()
    checks = {
        "has_contact": bool(re.search(r"@", text)),
        "has_skills_section": "skill" in lower,
        "has_education_section": "education" in lower or bool(education),
        "has_projects": "project" in lower,
        "enough_skills": len(skills) >= 5,
        "enough_length": 400 <= len(text) <= 8000,
    }
    score = round(100 * sum(1 for v in checks.values() if v) / len(checks), 1)
    return {"score": score, "checks": checks}


def _experience_years(text: str) -> float:
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)", text.lower())
    values = [float(m) for m in matches if float(m) < 40]
    return max(values) if values else 0.0


def _education(text: str) -> str:
    blob = text.lower()
    mapping = [
        ("ph.d", "Ph.D"),
        ("phd", "Ph.D"),
        ("m.tech", "M.Tech"),
        ("mtech", "M.Tech"),
        ("mba", "MBA"),
        ("mca", "MCA"),
        ("b.tech", "B.Tech"),
        ("btech", "B.Tech"),
        ("b.e", "B.E"),
        ("be ", "B.E"),
        ("bca", "BCA"),
        ("b.sc", "B.Sc"),
        ("bsc", "B.Sc"),
    ]
    found = []
    for needle, label in mapping:
        if needle in blob and label not in found:
            found.append(label)
    return ", ".join(found)


def _first_match(pattern: str, text: str) -> str:
    m = re.search(pattern, text)
    return m.group(0) if m else ""
