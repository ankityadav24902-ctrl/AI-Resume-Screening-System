from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from jrs.bm25 import BM25Okapi
from jrs.models import Application, Job, SavedJob, User
from jrs.preprocess import clean_text, split_skills, tokenize
from jrs.skills import expand_skills_text, extract_skills, infer_implicit_skills, skill_gap

DEFAULT_WEIGHTS = {
    "tfidf": 0.32,
    "lsa": 0.18,
    "bm25": 0.15,
    "skill": 0.18,
    "preference": 0.12,
    "collab": 0.05,
}

_ENGINE_CACHE: dict = {"key": None, "engine": None}


@dataclass
class MatchResult:
    job: Job
    score: float
    tfidf: float
    lsa: float
    bm25: float
    skill: float
    preference: float
    collab: float
    gap: dict
    overlap_terms: list[str]
    implicit: list[str] = field(default_factory=list)
    explanation: str = ""


class RecommendationEngine:
    def __init__(self, jobs: list[Job]):
        self.jobs = jobs
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            max_features=10000,
            sublinear_tf=True,
        )
        corpus = [clean_text(_job_document(job)) for job in jobs]
        token_corpus = [tokenize(_job_document(job)) for job in jobs]
        if not corpus:
            self.tfidf_matrix = None
            self.lsa_matrix = None
            self.bm25 = None
            self.feature_names = np.array([])
            return
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
        self.feature_names = np.array(self.vectorizer.get_feature_names_out())
        n_components = min(80, self.tfidf_matrix.shape[0] - 1, self.tfidf_matrix.shape[1] - 1)
        if n_components >= 2:
            self.svd = TruncatedSVD(n_components=n_components, random_state=42)
            self.lsa_matrix = self.svd.fit_transform(self.tfidf_matrix)
        else:
            self.svd = None
            self.lsa_matrix = None
        self.bm25 = BM25Okapi(token_corpus)

    def recommend(
        self,
        user: User,
        filters: dict | None = None,
        top_k: int = 20,
        extra_text: str = "",
        weights: dict | None = None,
    ) -> list[MatchResult]:
        scored = self._score_all(user, extra_text=extra_text, weights=weights)
        filtered = [r for r in scored if _passes_filters(r.job, filters or {}, r.score)]
        filtered.sort(key=lambda r: r.score, reverse=True)
        return filtered[:top_k]

    def _score_all(self, user: User, extra_text: str = "", weights: dict | None = None) -> list[MatchResult]:
        if not self.jobs or self.tfidf_matrix is None:
            return []
        w = {**DEFAULT_WEIGHTS, **(weights or {})}
        total_w = sum(w.values()) or 1
        w = {k: v / total_w for k, v in w.items()}

        explicit = extract_skills(user.profile_text() + " " + extra_text) or split_skills(user.skills)
        implicit = infer_implicit_skills(explicit)
        profile = " ".join(
            [
                user.profile_text(),
                extra_text,
                expand_skills_text(user.skills or ""),
                " ".join(implicit),
            ]
        )
        cleaned = clean_text(profile)
        if not cleaned:
            return []

        query = self.vectorizer.transform([cleaned])
        tfidf_scores = cosine_similarity(query, self.tfidf_matrix).ravel()
        if self.lsa_matrix is not None and self.svd is not None:
            query_lsa = self.svd.transform(query)
            lsa_scores = cosine_similarity(query_lsa, self.lsa_matrix).ravel()
        else:
            lsa_scores = np.zeros_like(tfidf_scores)
        bm25_scores = np.array(self.bm25.scores(tokenize(profile))) if self.bm25 else np.zeros_like(tfidf_scores)
        collab_boost = _collaborative_boost(user, self.jobs)
        candidate_skills = explicit

        results: list[MatchResult] = []
        for idx, job in enumerate(self.jobs):
            job_skills = split_skills(job.skills)
            gap = skill_gap(candidate_skills, job_skills)
            skill_score = gap["coverage"] / 100.0
            pref = _preference_score(user, job)
            collab = float(collab_boost.get(job.id, 0.0))
            hybrid = (
                w["tfidf"] * float(tfidf_scores[idx])
                + w["lsa"] * float(lsa_scores[idx])
                + w["bm25"] * float(bm25_scores[idx])
                + w["skill"] * skill_score
                + w["preference"] * pref
                + w["collab"] * collab
            )
            overlap = _top_overlap_terms(query, self.tfidf_matrix[idx], self.feature_names)
            explanation = _explain(gap, overlap, pref, collab)
            results.append(
                MatchResult(
                    job=job,
                    score=round(hybrid * 100, 1),
                    tfidf=round(float(tfidf_scores[idx]) * 100, 1),
                    lsa=round(float(lsa_scores[idx]) * 100, 1),
                    bm25=round(float(bm25_scores[idx]) * 100, 1),
                    skill=round(skill_score * 100, 1),
                    preference=round(pref * 100, 1),
                    collab=round(collab * 100, 1),
                    gap=gap,
                    overlap_terms=overlap,
                    implicit=implicit,
                    explanation=explanation,
                )
            )
        return results

    def rank_by_method(self, user: User, method: str, top_k: int = 10) -> list[MatchResult]:
        scored = self._score_all(user)
        key = {
            "tfidf": lambda r: r.tfidf,
            "lsa": lambda r: r.lsa,
            "bm25": lambda r: r.bm25,
            "skill": lambda r: r.skill,
            "hybrid": lambda r: r.score,
        }.get(method, lambda r: r.score)
        scored.sort(key=key, reverse=True)
        return scored[:top_k]


def get_engine() -> RecommendationEngine:
    jobs = Job.query.order_by(Job.id).all()
    key = (len(jobs), jobs[-1].id if jobs else 0)
    if _ENGINE_CACHE["engine"] is None or _ENGINE_CACHE["key"] != key:
        _ENGINE_CACHE["engine"] = RecommendationEngine(jobs)
        _ENGINE_CACHE["key"] = key
    return _ENGINE_CACHE["engine"]


def invalidate_engine() -> None:
    _ENGINE_CACHE["engine"] = None
    _ENGINE_CACHE["key"] = None


def _job_document(job: Job) -> str:
    return " ".join(
        [
            job.title,
            job.category,
            job.skills,
            expand_skills_text(job.skills),
            job.qualifications,
            job.description,
            job.experience_level,
            job.location,
        ]
    )


def _preference_score(user: User, job: Job) -> float:
    score = 0.0
    checks = 0
    if user.preferred_location:
        checks += 1
        loc = user.preferred_location.lower()
        if loc in job.location.lower() or (loc == "remote" and job.remote):
            score += 1
    if user.preferred_category:
        checks += 1
        if user.preferred_category.lower() in job.category.lower() or user.preferred_category.lower() in job.title.lower():
            score += 1
    if user.employment_type:
        checks += 1
        if user.employment_type.lower() in job.employment_type.lower():
            score += 1
    if user.expected_salary:
        checks += 1
        if job.salary_max >= user.expected_salary * 0.7:
            score += 1
    if user.experience_years is not None:
        checks += 1
        if job.min_experience <= (user.experience_years or 0) + 1:
            score += 1
    return score / checks if checks else 0.5


def _passes_filters(job: Job, filters: dict, score: float) -> bool:
    category = (filters.get("category") or "").strip()
    location = (filters.get("location") or "").strip()
    level = (filters.get("experience_level") or "").strip()
    emp = (filters.get("employment_type") or "").strip()
    remote = filters.get("remote")
    if category and category.lower() not in job.category.lower():
        return False
    if location and location.lower() not in job.location.lower() and not (
        location.lower() == "remote" and job.remote
    ):
        return False
    if level and level.lower() not in job.experience_level.lower():
        return False
    if emp and emp.lower() not in job.employment_type.lower():
        return False
    if remote in ("1", "true", True, "on") and not job.remote:
        return False
    min_score = filters.get("min_score")
    if min_score not in (None, ""):
        try:
            if score < float(min_score):
                return False
        except ValueError:
            pass
    return True


def _top_overlap_terms(query, job_vec, feature_names, k: int = 8) -> list[str]:
    q = query.toarray().ravel()
    j = job_vec.toarray().ravel()
    contrib = q * j
    if contrib.sum() == 0:
        return []
    top_idx = contrib.argsort()[::-1][:k]
    return [feature_names[i] for i in top_idx if contrib[i] > 0]


def _explain(gap: dict, overlap: list[str], pref: float, collab: float) -> str:
    bits = []
    if gap.get("matched"):
        bits.append(f"Matched skills: {', '.join(gap['matched'][:4])}")
    if overlap:
        bits.append(f"Shared terms: {', '.join(overlap[:4])}")
    if pref >= 0.6:
        bits.append("Fits your location/category/salary preferences")
    if collab >= 0.4:
        bits.append("Also saved by similar candidates")
    return " · ".join(bits) if bits else "Textual similarity to your profile"


def _collaborative_boost(user: User, jobs: list[Job]) -> dict[int, float]:
    my_ids = {row.job_id for row in SavedJob.query.filter_by(user_id=user.id).all()}
    my_ids |= {row.job_id for row in Application.query.filter_by(user_id=user.id).all()}
    if not my_ids:
        return {}

    other_saves = SavedJob.query.filter(SavedJob.user_id != user.id).all()
    other_apps = Application.query.filter(Application.user_id != user.id).all()
    user_jobs: dict[int, set[int]] = {}
    for row in other_saves + other_apps:
        user_jobs.setdefault(row.user_id, set()).add(row.job_id)

    related: dict[int, float] = {}
    for _, jobs_set in user_jobs.items():
        overlap = len(my_ids & jobs_set)
        if overlap == 0:
            continue
        for jid in jobs_set - my_ids:
            related[jid] = related.get(jid, 0) + overlap

    if not related:
        saved_jobs = Job.query.filter(Job.id.in_(my_ids)).all()
        cats = {j.category for j in saved_jobs}
        return {job.id: 0.6 if job.category in cats and job.id not in my_ids else 0.0 for job in jobs}

    max_v = max(related.values()) or 1
    return {job.id: related.get(job.id, 0) / max_v for job in jobs}


def evaluate_precision_at_k(results: list[MatchResult], relevant_categories: set[str], k: int = 10) -> dict:
    top = results[:k]
    if not top:
        return {"precision": 0, "recall": 0, "f1": 0, "ndcg": 0, "map": 0, "k": k, "hits": 0}
    rel = [1.0 if r.job.category in relevant_categories else 0.0 for r in top]
    hits = int(sum(rel))
    precision = hits / len(top)
    all_relevant = max(sum(1 for r in results if r.job.category in relevant_categories), 1)
    recall = hits / all_relevant
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0
    dcg = sum(rel_i / np.log2(i + 2) for i, rel_i in enumerate(rel))
    ideal = sorted(rel, reverse=True)
    idcg = sum(rel_i / np.log2(i + 2) for i, rel_i in enumerate(ideal)) or 1
    ndcg = dcg / idcg
    ap = 0.0
    seen = 0
    for i, rel_i in enumerate(rel, start=1):
        if rel_i:
            seen += 1
            ap += seen / i
    map_score = ap / hits if hits else 0
    return {
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "ndcg": round(float(ndcg), 3),
        "map": round(map_score, 3),
        "k": k,
        "hits": hits,
    }


def compare_methods(engine: RecommendationEngine, user: User, k: int = 10) -> dict:
    methods = ["tfidf", "lsa", "bm25", "skill", "hybrid"]
    tables = {m: engine.rank_by_method(user, m, top_k=k) for m in methods}
    hybrid_ids = [r.job.id for r in tables["hybrid"]]
    overlap = {}
    for m, rows in tables.items():
        ids = [r.job.id for r in rows]
        overlap[m] = round(len(set(ids) & set(hybrid_ids)) / max(len(hybrid_ids), 1), 3)
    return {"tables": tables, "overlap_with_hybrid": overlap}
