from __future__ import annotations

from pathlib import Path

from flask import (
    Blueprint,
    Response,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import or_
from werkzeug.utils import secure_filename

from jrs import db
from jrs.coach import ats_vs_job, cover_letter, interview_pack, ladder_for
from jrs.insights import fairness_report, market_snapshot
from jrs.learning import guidance_for
from jrs.models import Application, Job, RecommendationLog, SavedJob
from jrs.parser import allowed_file, extract_text_from_file, parse_resume
from jrs.recommend import (
    DEFAULT_WEIGHTS,
    compare_methods,
    evaluate_precision_at_k,
    get_engine,
)
from jrs.skills import CANONICAL_SKILLS, extract_skills, skill_gap
from jrs.preprocess import split_skills

main_bp = Blueprint("main", __name__)


def _weights_from_request() -> dict:
    weights = dict(DEFAULT_WEIGHTS)
    for key in weights:
        raw = request.args.get(f"w_{key}") or request.form.get(f"w_{key}")
        if raw not in (None, ""):
            try:
                weights[key] = max(0.0, float(raw))
            except ValueError:
                pass
    return weights


def _filters_from_request() -> dict:
    return {
        "category": request.args.get("category") or request.form.get("category") or "",
        "location": request.args.get("location") or request.form.get("location") or "",
        "experience_level": request.args.get("experience_level") or request.form.get("experience_level") or "",
        "employment_type": request.args.get("employment_type") or request.form.get("employment_type") or "",
        "remote": request.args.get("remote") or request.form.get("remote") or "",
        "min_score": request.args.get("min_score") or request.form.get("min_score") or "",
    }


def _meta() -> dict:
    jobs = Job.query.all()
    return {
        "categories": sorted({j.category for j in jobs}),
        "locations": sorted({j.location for j in jobs}),
        "levels": sorted({j.experience_level for j in jobs}),
        "types": sorted({j.employment_type for j in jobs}),
        "job_count": len(jobs),
    }


def _relevant_cats(user, recs) -> set[str]:
    if user.preferred_category:
        return {user.preferred_category}
    return {r.job.category for r in recs[:3]} if recs else set()


@main_bp.route("/")
def home():
    meta = _meta()
    market = market_snapshot()
    return render_template("index.html", meta=meta, market=market)


@main_bp.route("/about")
def about():
    return render_template("architecture.html", meta=_meta(), weights=DEFAULT_WEIGHTS)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    recs = get_engine().recommend(current_user, top_k=6) if current_user.profile_text() else []
    saved = SavedJob.query.filter_by(user_id=current_user.id).count()
    apps = Application.query.filter_by(user_id=current_user.id).count()
    skills = extract_skills(current_user.profile_text()) or split_skills(current_user.skills)
    return render_template(
        "dashboard.html",
        recs=recs,
        saved=saved,
        apps=apps,
        skills=skills,
        meta=_meta(),
    )


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_user.name = request.form.get("name", current_user.name).strip()
        current_user.education = request.form.get("education", "").strip()
        current_user.skills = request.form.get("skills", "").strip()
        current_user.experience_years = float(request.form.get("experience_years") or 0)
        current_user.preferred_category = request.form.get("preferred_category", "").strip()
        current_user.preferred_location = request.form.get("preferred_location", "").strip()
        current_user.employment_type = request.form.get("employment_type", "").strip()
        current_user.expected_salary = int(request.form.get("expected_salary") or 0)
        db.session.commit()
        flash("Profile saved. Recommendations will use the latest details.", "success")
        return redirect(url_for("main.recommend"))
    return render_template("profile.html", meta=_meta(), skill_hints=CANONICAL_SKILLS)


@main_bp.route("/resume", methods=["GET", "POST"])
@login_required
def resume():
    parsed = None
    if request.method == "POST":
        file = request.files.get("resume")
        if not file or not file.filename:
            flash("Please choose a resume file.", "danger")
            return render_template("resume.html", parsed=None)
        if not allowed_file(file.filename, current_app.config["ALLOWED_EXTENSIONS"]):
            flash("Only PDF, DOCX, and TXT files are supported.", "danger")
            return render_template("resume.html", parsed=None)
        filename = secure_filename(f"{current_user.id}_{file.filename}")
        path = Path(current_app.config["UPLOAD_FOLDER"]) / filename
        file.save(path)
        try:
            text = extract_text_from_file(path)
            parsed = parse_resume(text)
        except Exception as exc:
            flash(f"Could not read resume: {exc}", "danger")
            return render_template("resume.html", parsed=None)
        current_user.resume_text = parsed["text"][:20000]
        current_user.resume_filename = filename
        if parsed["skills"]:
            current_user.skills = ", ".join(parsed["skills"])
        if parsed["experience_years"]:
            current_user.experience_years = parsed["experience_years"]
        if parsed["education"]:
            current_user.education = parsed["education"]
        db.session.commit()
        flash("Resume processed. Skills, sections and ATS hygiene were extracted.", "success")
    return render_template("resume.html", parsed=parsed)


@main_bp.route("/jobs")
def jobs():
    q = (request.args.get("q") or "").strip().lower()
    filters = _filters_from_request()
    query = Job.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                Job.title.ilike(like),
                Job.company.ilike(like),
                Job.skills.ilike(like),
                Job.description.ilike(like),
            )
        )
    if filters["category"]:
        query = query.filter(Job.category == filters["category"])
    if filters["location"]:
        query = query.filter(Job.location == filters["location"])
    if filters["experience_level"]:
        query = query.filter(Job.experience_level == filters["experience_level"])
    if filters["employment_type"]:
        query = query.filter(Job.employment_type == filters["employment_type"])
    if filters["remote"] in ("1", "true", "on"):
        query = query.filter(Job.remote.is_(True))
    jobs = query.order_by(Job.posted_at.desc()).all()
    return render_template("jobs.html", jobs=jobs, filters=filters, q=q, meta=_meta())


@main_bp.route("/jobs/<int:job_id>")
def job_detail(job_id: int):
    job = Job.query.get_or_404(job_id)
    gap = None
    guidance = []
    match = None
    saved = False
    applied = False
    ats = None
    letter = ""
    pack = interview_pack(job, current_user if current_user.is_authenticated else None)
    if current_user.is_authenticated and current_user.profile_text():
        recs = get_engine().recommend(current_user, top_k=400)
        match = next((r for r in recs if r.job.id == job.id), None)
        cand = extract_skills(current_user.profile_text()) or split_skills(current_user.skills)
        gap = skill_gap(cand, split_skills(job.skills))
        guidance = guidance_for(gap["missing"])
        saved = SavedJob.query.filter_by(user_id=current_user.id, job_id=job.id).first() is not None
        applied = Application.query.filter_by(user_id=current_user.id, job_id=job.id).first() is not None
        ats = ats_vs_job(current_user, job)
        letter = cover_letter(current_user, job)
    similar = (
        Job.query.filter(Job.category == job.category, Job.id != job.id).limit(4).all()
    )
    return render_template(
        "job_detail.html",
        job=job,
        gap=gap,
        guidance=guidance,
        match=match,
        saved=saved,
        applied=applied,
        similar=similar,
        ats=ats,
        letter=letter,
        pack=pack,
        ladder=ladder_for(job.category),
    )


@main_bp.route("/recommend")
@login_required
def recommend():
    if not current_user.profile_text():
        flash("Add skills or upload a resume first.", "warning")
        return redirect(url_for("main.profile"))
    filters = _filters_from_request()
    weights = _weights_from_request()
    recs = get_engine().recommend(current_user, filters=filters, top_k=24, weights=weights)
    for r in recs[:12]:
        db.session.add(
            RecommendationLog(
                user_id=current_user.id,
                job_id=r.job.id,
                score=r.score,
                tfidf_score=r.tfidf,
                lsa_score=r.lsa,
                skill_score=r.skill,
                bm25_score=r.bm25,
            )
        )
    db.session.commit()
    metrics = evaluate_precision_at_k(recs, _relevant_cats(current_user, recs), k=10)
    return render_template(
        "recommend.html",
        recs=recs,
        filters=filters,
        meta=_meta(),
        metrics=metrics,
        weights=weights,
    )


@main_bp.route("/recommend.csv")
@login_required
def recommend_csv():
    recs = get_engine().recommend(current_user, filters=_filters_from_request(), top_k=30)
    lines = ["rank,title,company,location,score,tfidf,lsa,bm25,skill"]
    for i, r in enumerate(recs, start=1):
        lines.append(
            f'{i},"{r.job.title}","{r.job.company}","{r.job.location}",{r.score},{r.tfidf},{r.lsa},{r.bm25},{r.skill}'
        )
    return Response("\n".join(lines), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=recommendations.csv"})


@main_bp.route("/skill-gap/<int:job_id>")
@login_required
def skill_gap_page(job_id: int):
    job = Job.query.get_or_404(job_id)
    cand = extract_skills(current_user.profile_text()) or split_skills(current_user.skills)
    gap = skill_gap(cand, split_skills(job.skills))
    guidance = guidance_for(gap["missing"])
    return render_template("skill_gap.html", job=job, gap=gap, guidance=guidance, ladder=ladder_for(job.category))


@main_bp.route("/career")
@login_required
def career():
    skills = extract_skills(current_user.profile_text()) or split_skills(current_user.skills)
    recs = get_engine().recommend(current_user, top_k=8) if current_user.profile_text() else []
    missing = []
    for r in recs[:5]:
        missing.extend(r.gap.get("missing", []))
    seen = set()
    unique_missing = []
    for s in missing:
        if s not in seen:
            seen.add(s)
            unique_missing.append(s)
    guidance = guidance_for(unique_missing[:8])
    ladders = {r.job.category: ladder_for(r.job.category) for r in recs}
    implicit = recs[0].implicit if recs else []
    return render_template(
        "career.html",
        skills=skills,
        recs=recs,
        guidance=guidance,
        ladders=ladders,
        implicit=implicit,
    )


@main_bp.route("/insights")
def insights():
    return render_template("insights.html", market=market_snapshot(), meta=_meta())


@main_bp.route("/lab")
@login_required
def ranking_lab():
    if not current_user.profile_text():
        flash("Complete your profile to run the ranking lab.", "warning")
        return redirect(url_for("main.profile"))
    comparison = compare_methods(get_engine(), current_user, k=8)
    return render_template("lab.html", comparison=comparison, meta=_meta())


@main_bp.route("/fairness")
@login_required
def fairness():
    recs = get_engine().recommend(current_user, top_k=40) if current_user.profile_text() else []
    report = fairness_report(recs)
    return render_template("fairness.html", recs=recs, report=report)


@main_bp.route("/compare")
@login_required
def compare_jobs():
    a_id = request.args.get("a", type=int)
    b_id = request.args.get("b", type=int)
    jobs = Job.query.order_by(Job.title).all()
    left = Job.query.get(a_id) if a_id else None
    right = Job.query.get(b_id) if b_id else None
    pack = {"left": None, "right": None}
    if left and current_user.profile_text():
        pack["left"] = ats_vs_job(current_user, left)
    if right and current_user.profile_text():
        pack["right"] = ats_vs_job(current_user, right)
    return render_template("compare.html", jobs=jobs, left=left, right=right, pack=pack)


@main_bp.route("/applications")
@login_required
def applications():
    rows = Application.query.filter_by(user_id=current_user.id).order_by(Application.created_at.desc()).all()
    items = []
    for row in rows:
        job = Job.query.get(row.job_id)
        if job:
            items.append((row, job))
    return render_template("applications.html", items=items)


@main_bp.route("/applications/<int:app_id>", methods=["POST"])
@login_required
def update_application(app_id: int):
    row = Application.query.filter_by(id=app_id, user_id=current_user.id).first_or_404()
    row.status = request.form.get("status", row.status)
    row.notes = request.form.get("notes", row.notes or "")
    db.session.commit()
    flash("Application updated.", "success")
    return redirect(url_for("main.applications"))


@main_bp.route("/saved")
@login_required
def saved():
    rows = SavedJob.query.filter_by(user_id=current_user.id).order_by(SavedJob.created_at.desc()).all()
    jobs = [Job.query.get(r.job_id) for r in rows]
    apps = {a.job_id for a in Application.query.filter_by(user_id=current_user.id).all()}
    return render_template("saved.html", jobs=jobs, apps=apps)


@main_bp.route("/save/<int:job_id>", methods=["POST"])
@login_required
def save_job(job_id: int):
    Job.query.get_or_404(job_id)
    if not SavedJob.query.filter_by(user_id=current_user.id, job_id=job_id).first():
        db.session.add(SavedJob(user_id=current_user.id, job_id=job_id))
        db.session.commit()
        flash("Job saved. This interaction improves hybrid ranking.", "success")
    return redirect(request.referrer or url_for("main.job_detail", job_id=job_id))


@main_bp.route("/apply/<int:job_id>", methods=["POST"])
@login_required
def apply_job(job_id: int):
    job = Job.query.get_or_404(job_id)
    existing = Application.query.filter_by(user_id=current_user.id, job_id=job_id).first()
    if not existing:
        letter = cover_letter(current_user, job) if current_user.profile_text() else ""
        db.session.add(Application(user_id=current_user.id, job_id=job_id, cover_letter=letter))
        db.session.commit()
        flash("Application recorded with an auto-drafted cover letter.", "success")
    return redirect(request.referrer or url_for("main.job_detail", job_id=job_id))


@main_bp.route("/evaluate")
@login_required
def evaluate():
    recs = get_engine().recommend(current_user, top_k=20) if current_user.profile_text() else []
    preferred = current_user.preferred_category or (recs[0].job.category if recs else "AI/ML")
    metrics = evaluate_precision_at_k(recs, {preferred}, k=10)
    logs = (
        RecommendationLog.query.filter_by(user_id=current_user.id)
        .order_by(RecommendationLog.created_at.desc())
        .limit(20)
        .all()
    )
    return render_template("evaluate.html", recs=recs, metrics=metrics, preferred=preferred, logs=logs)


@main_bp.route("/api/recommend")
@login_required
def api_recommend():
    recs = get_engine().recommend(current_user, filters=_filters_from_request(), top_k=10, weights=_weights_from_request())
    return jsonify(
        [
            {
                "id": r.job.id,
                "title": r.job.title,
                "company": r.job.company,
                "score": r.score,
                "tfidf": r.tfidf,
                "lsa": r.lsa,
                "bm25": r.bm25,
                "skill": r.skill,
                "explanation": r.explanation,
            }
            for r in recs
        ]
    )


@main_bp.route("/api/skills")
def api_skills():
    q = (request.args.get("q") or "").lower()
    hits = [s for s in CANONICAL_SKILLS if q in s][:20] if q else CANONICAL_SKILLS[:20]
    return jsonify(hits)


@main_bp.route("/health")
def health():
    return jsonify({"ok": True, "jobs": Job.query.count()})
