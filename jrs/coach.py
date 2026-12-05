from __future__ import annotations

from jrs.models import Job, User
from jrs.preprocess import split_skills
from jrs.skills import extract_skills, skill_gap


def ats_vs_job(user: User, job: Job) -> dict:
    profile = user.profile_text()
    cand = extract_skills(profile) or split_skills(user.skills)
    gap = skill_gap(cand, split_skills(job.skills))
    text = (user.resume_text or "").lower()
    title_hit = job.title.lower().split()[0] in text if job.title else False
    education_ok = bool(user.education) and (
        not job.qualifications or any(part.lower() in (user.education or "").lower() for part in job.qualifications.replace("/", " ").split())
    )
    exp_ok = (user.experience_years or 0) + 1 >= (job.min_experience or 0)
    length_ok = 400 <= len(user.resume_text or "") <= 8000
    checks = {
        "skill_coverage": gap["coverage"] >= 50,
        "mentions_role_family": title_hit or job.category.lower() in text,
        "education_present": education_ok,
        "experience_band": exp_ok,
        "resume_length": length_ok or bool(user.skills),
    }
    score = round(
        0.45 * gap["coverage"]
        + 15 * sum(1 for v in list(checks.values())[1:] if v),
        1,
    )
    score = min(score, 100)
    return {"score": score, "gap": gap, "checks": checks, "skills": cand}


def cover_letter(user: User, job: Job) -> str:
    cand = extract_skills(user.profile_text()) or split_skills(user.skills)
    gap = skill_gap(cand, split_skills(job.skills))
    matched = ", ".join(gap["matched"][:6]) or (user.skills or "core technical skills")
    missing = ", ".join(gap["missing"][:4])
    loc = job.location
    return (
        f"Dear Hiring Manager at {job.company},\n\n"
        f"I am {user.name}, a {user.education or 'graduate'} candidate with "
        f"{user.experience_years or 0:.0f} year(s) of experience. I am writing to apply for the "
        f"{job.title} role in {loc}.\n\n"
        f"My profile aligns with this vacancy through {matched}. "
        f"I have worked on academic and project work involving resume analysis, ranking, and NLP, "
        f"which maps well to the responsibilities described.\n\n"
        + (
            f"I am actively building proficiency in {missing} and can ramp up quickly.\n\n"
            if missing
            else ""
        )
        + "I would welcome the opportunity to discuss how I can contribute to your team.\n\n"
        f"Sincerely,\n{user.name}\n{user.email}"
    )


def interview_pack(job: Job, user: User | None = None) -> dict:
    skills = split_skills(job.skills)
    technical = [
        f"Walk me through a project where you used {s}."
        for s in skills[:5]
    ]
    if "python" in skills:
        technical.append("How would you design a TF-IDF + cosine similarity job matcher in Python?")
    if "sql" in skills:
        technical.append("Write a query that ranks applicants by skill overlap with a job.")
    if "machine learning" in skills or "nlp" in skills:
        technical.append("TF-IDF vs BM25 vs embeddings — when would you pick each for job matching?")
    behavioural = [
        "Tell me about a time you learned a skill quickly to complete a project.",
        "How do you prioritise when several job applications are open at once?",
        f"Why {job.company}, and why this {job.title} role?",
    ]
    hr = [
        f"Are you open to {job.employment_type.lower()} work in {job.location}?",
        f"This role asks for about {job.min_experience:.0f}–{job.max_experience:.0f} years. How do you map your experience?",
    ]
    prep = []
    if user:
        gap = skill_gap(extract_skills(user.profile_text()) or split_skills(user.skills), skills)
        for s in gap["missing"][:5]:
            prep.append(f"Revise fundamentals of {s} and prepare one example.")
    return {
        "technical": technical,
        "behavioural": behavioural,
        "hr": hr,
        "prep": prep or ["Re-read the job description and match each requirement to a story."],
    }


CAREER_LADDERS = {
    "AI/ML": ["ML Intern", "Junior ML Engineer", "AI Engineer", "Senior ML Engineer", "ML Architect"],
    "Data Science": ["Data Analyst", "Product Analyst", "Data Scientist", "Senior Data Scientist", "Head of Data"],
    "Software Development": ["Intern", "Junior Developer", "Software Engineer", "Senior Engineer", "Tech Lead"],
    "Web Development": ["Frontend Intern", "Frontend Developer", "Full Stack Developer", "Senior Full Stack", "Engineering Manager"],
    "Cloud/DevOps": ["Cloud Intern", "Cloud Engineer", "DevOps Engineer", "SRE", "Platform Lead"],
    "Cybersecurity": ["SOC Analyst", "Cybersecurity Analyst", "Security Engineer", "Security Architect"],
}


def ladder_for(category: str) -> list[str]:
    return CAREER_LADDERS.get(category, ["Entry role", "Mid-level specialist", "Senior specialist", "Lead"])
