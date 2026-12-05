from sqlalchemy import inspect, text

from jrs import db


def ensure_columns() -> None:
    """SQLite create_all does not migrate; add columns used by the advanced build."""
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    wanted = {
        "application": {"notes": "TEXT DEFAULT ''", "cover_letter": "TEXT DEFAULT ''"},
        "recommendation_log": {"bm25_score": "FLOAT DEFAULT 0"},
    }
    for table, cols in wanted.items():
        if table not in tables:
            continue
        existing = {c["name"] for c in inspector.get_columns(table)}
        for name, ddl in cols.items():
            if name not in existing:
                db.session.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
    db.session.commit()
