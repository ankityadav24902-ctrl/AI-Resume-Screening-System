import csv
import io

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from jrs import db
from jrs.models import Application, Job, RecommendationLog, SavedJob, User
from jrs.recommend import invalidate_engine

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _admin_only():
    return current_user.is_authenticated and current_user.is_admin


@admin_bp.route("/jobs", methods=["GET", "POST"])
@login_required
def jobs():
    if not _admin_only():
        flash("Admin access required.", "danger")
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        job = Job(
            title=request.form.get("title", "").strip(),
            company=request.form.get("company", "").strip(),
            location=request.form.get("location", "").strip(),
            category=request.form.get("category", "").strip(),
            employment_type=request.form.get("employment_type", "Full-time"),
            experience_level=request.form.get("experience_level", "Entry"),
            min_experience=float(request.form.get("min_experience") or 0),
            max_experience=float(request.form.get("max_experience") or 5),
            salary_min=int(request.form.get("salary_min") or 0),
            salary_max=int(request.form.get("salary_max") or 0),
            skills=request.form.get("skills", "").strip(),
            qualifications=request.form.get("qualifications", "").strip(),
            description=request.form.get("description", "").strip(),
            remote=bool(request.form.get("remote")),
        )
        if not job.title or not job.company:
            flash("Title and company are required.", "danger")
        else:
            db.session.add(job)
            db.session.commit()
            invalidate_engine()
            flash("Job listing added.", "success")
            return redirect(url_for("admin.jobs"))
    jobs = Job.query.order_by(Job.id.desc()).all()
    users = User.query.count()
    return render_template("admin_jobs.html", jobs=jobs, users=users)


@admin_bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required
def delete_job(job_id: int):
    if not _admin_only():
        flash("Admin access required.", "danger")
        return redirect(url_for("main.dashboard"))
    job = Job.query.get_or_404(job_id)
    SavedJob.query.filter_by(job_id=job.id).delete()
    Application.query.filter_by(job_id=job.id).delete()
    RecommendationLog.query.filter_by(job_id=job.id).delete()
    db.session.delete(job)
    db.session.commit()
    invalidate_engine()
    flash("Listing removed.", "success")
    return redirect(url_for("admin.jobs"))


@admin_bp.route("/import", methods=["POST"])
@login_required
def import_csv():
    if not _admin_only():
        flash("Admin access required.", "danger")
        return redirect(url_for("main.dashboard"))
    file = request.files.get("csv")
    if not file or not file.filename.endswith(".csv"):
        flash("Upload a CSV with title,company,location,category,skills,description.", "danger")
        return redirect(url_for("admin.jobs"))
    text = file.read().decode("utf-8", errors="ignore")
    reader = csv.DictReader(io.StringIO(text))
    added = 0
    for row in reader:
        title = (row.get("title") or "").strip()
        company = (row.get("company") or "").strip()
        if not title or not company:
            continue
        db.session.add(
            Job(
                title=title,
                company=company,
                location=(row.get("location") or "India").strip(),
                category=(row.get("category") or "Software Development").strip(),
                employment_type=(row.get("employment_type") or "Full-time").strip(),
                experience_level=(row.get("experience_level") or "Entry").strip(),
                skills=(row.get("skills") or "").strip(),
                qualifications=(row.get("qualifications") or "B.Tech").strip(),
                description=(row.get("description") or title).strip(),
                remote=(row.get("remote") or "").lower() in ("1", "true", "yes"),
            )
        )
        added += 1
    db.session.commit()
    invalidate_engine()
    flash(f"Imported {added} jobs. Recommendation engine rebuilt.", "success")
    return redirect(url_for("admin.jobs"))
