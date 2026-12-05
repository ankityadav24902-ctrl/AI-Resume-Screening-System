from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = "joblens-academic-prototype-change-in-production"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{(ROOT / 'instance' / 'joblens.db').as_posix()}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = str(ROOT / "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
