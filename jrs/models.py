from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from jrs import db, login_manager


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    education = db.Column(db.String(200), default="")
    skills = db.Column(db.Text, default="")
    experience_years = db.Column(db.Float, default=0)
    preferred_category = db.Column(db.String(80), default="")
    preferred_location = db.Column(db.String(80), default="")
    employment_type = db.Column(db.String(40), default="")
    expected_salary = db.Column(db.Integer, default=0)
    resume_text = db.Column(db.Text, default="")
    resume_filename = db.Column(db.String(255), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def profile_text(self) -> str:
        parts = [
            self.education or "",
            self.skills or "",
            self.resume_text or "",
            self.preferred_category or "",
            f"{self.experience_years} years experience" if self.experience_years else "",
        ]
        return " ".join(p for p in parts if p).strip()


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    company = db.Column(db.String(160), nullable=False)
    location = db.Column(db.String(80), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    employment_type = db.Column(db.String(40), default="Full-time")
    experience_level = db.Column(db.String(40), default="Entry")
    min_experience = db.Column(db.Float, default=0)
    max_experience = db.Column(db.Float, default=5)
    salary_min = db.Column(db.Integer, default=0)
    salary_max = db.Column(db.Integer, default=0)
    skills = db.Column(db.Text, default="")
    qualifications = db.Column(db.String(200), default="")
    description = db.Column(db.Text, default="")
    remote = db.Column(db.Boolean, default=False)
    posted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def combined_text(self) -> str:
        return " ".join(
            [
                self.title,
                self.company,
                self.category,
                self.experience_level,
                self.skills or "",
                self.qualifications or "",
                self.description or "",
                self.location,
            ]
        )


class SavedJob(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint("user_id", "job_id"),)


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    status = db.Column(db.String(40), default="Applied")
    notes = db.Column(db.Text, default="")
    cover_letter = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint("user_id", "job_id"),)


class RecommendationLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    score = db.Column(db.Float, default=0)
    tfidf_score = db.Column(db.Float, default=0)
    lsa_score = db.Column(db.Float, default=0)
    skill_score = db.Column(db.Float, default=0)
    bm25_score = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
