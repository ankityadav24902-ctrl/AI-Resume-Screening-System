from __future__ import annotations

from collections import Counter, defaultdict

from jrs.models import Job
from jrs.preprocess import split_skills


def market_snapshot() -> dict:
    jobs = Job.query.all()
    if not jobs:
        return {"jobs": 0, "skills": [], "categories": [], "locations": [], "salary": []}
    skill_counts: Counter[str] = Counter()
    cat_counts: Counter[str] = Counter()
    loc_counts: Counter[str] = Counter()
    salary_by_cat: dict[str, list[int]] = defaultdict(list)
    remote = 0
    for job in jobs:
        for s in split_skills(job.skills):
            skill_counts[s] += 1
        cat_counts[job.category] += 1
        loc_counts[job.location] += 1
        if job.salary_max:
            salary_by_cat[job.category].append(job.salary_max)
        if job.remote:
            remote += 1
    top_skills = skill_counts.most_common(18)
    peak = top_skills[0][1] if top_skills else 1
    return {
        "jobs": len(jobs),
        "remote_pct": round(100 * remote / len(jobs), 1),
        "skills": [{"name": n, "count": c, "pct": round(100 * c / peak, 1)} for n, c in top_skills],
        "categories": [{"name": n, "count": c} for n, c in cat_counts.most_common()],
        "locations": [{"name": n, "count": c} for n, c in loc_counts.most_common(12)],
        "salary": [
            {
                "name": cat,
                "avg": int(sum(vals) / len(vals)),
                "max": max(vals),
            }
            for cat, vals in sorted(salary_by_cat.items(), key=lambda kv: -sum(kv[1]) / len(kv[1]))
        ],
    }


def fairness_report(results) -> dict:
    """Evaluate ranking using job-related attributes only (synopsis 6.4 / literature)."""
    if not results:
        return {"groups": [], "spread": 0, "note": "No results"}
    by_loc: dict[str, list[float]] = defaultdict(list)
    by_level: dict[str, list[float]] = defaultdict(list)
    for r in results:
        by_loc[r.job.location].append(r.score)
        by_level[r.job.experience_level].append(r.score)

    def summarise(bucket: dict[str, list[float]]):
        rows = []
        for name, vals in sorted(bucket.items(), key=lambda kv: -sum(kv[1]) / len(kv[1])):
            rows.append(
                {
                    "name": name,
                    "n": len(vals),
                    "avg": round(sum(vals) / len(vals), 1),
                    "max": round(max(vals), 1),
                }
            )
        return rows

    avgs = [sum(v) / len(v) for v in by_loc.values() if v]
    spread = round(max(avgs) - min(avgs), 1) if avgs else 0
    return {
        "groups": summarise(by_loc),
        "levels": summarise(by_level),
        "spread": spread,
        "signals": [
            "Skills extracted from resume/profile",
            "TF-IDF / LSA / BM25 textual similarity",
            "Experience band, category, location, salary preference",
            "Collaborative saves/applies (no demographic fields)",
        ],
        "excluded": ["Gender", "Race", "Age", "Photograph", "Religion"],
        "note": (
            "The engine never stores or scores protected attributes. "
            "Location/level score gaps can still appear because jobs cluster in metros "
            "and mid-level roles have richer descriptions — inspect, do not hide."
        ),
    }
