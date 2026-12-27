"""SQLite boundary and first-start synthetic seed; never connects to external databases."""
from __future__ import annotations

import hashlib
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")
ITERATIONS = 600_000


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def password_digest(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), ITERATIONS).hex()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@contextmanager
def connect(path: Path):
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def record_audit(conn: sqlite3.Connection, actor: str, action: str, target: str):
    conn.execute(
        "INSERT INTO audit(actor,action,target,created_at) VALUES(?,?,?,?)",
        (actor, action, target, utc_now()),
    )


def initialize(path: Path, supplied_passwords: dict[str, str] | None = None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with connect(path) as conn:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            for username, role, env_var in (
                ("analyst", "analyst", "CYBER_SQUAD_DEMO_PASSWORD"),
                ("viewer", "viewer", "CYBER_SQUAD_VIEWER_PASSWORD"),
            ):
                supplied = (supplied_passwords or {}).get(username) or os.getenv(env_var)
                password = supplied or secrets.token_urlsafe(14)
                if len(password) < 12:
                    raise ValueError(f"{env_var} must be at least 12 characters")
                salt = secrets.token_hex(16)
                conn.execute(
                    "INSERT INTO users(username,role,salt,password_hash) VALUES(?,?,?,?)",
                    (username, role, salt, password_digest(password, salt)),
                )
                if not supplied:
                    print(f"First-start local demo login: {username} / {password}", flush=True)
            record_audit(conn, "system", "initialized", "local synthetic database")
        if conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0] == 0:
            first = conn.execute(
                "INSERT INTO cases(title,description,status,created_at) VALUES(?,?,?,?)",
                ("Synthetic training case", "Fictional research exercise for demonstrating evidence integrity and case management.", "review", utc_now()),
            ).lastrowid
            for label, content in (
                ("Sample note", "Fictional training note: sample device reviewed."),
                ("Sample log", "Synthetic event record for a demo environment."),
            ):
                conn.execute(
                    "INSERT INTO evidence(case_id,label,content,sha256,created_at) VALUES(?,?,?,?,?)",
                    (first, label, content, sha256_text(content), utc_now()),
                )
            record_audit(conn, "system", "seeded", "fictional case and evidence")

    if os.name == "posix":
        path.chmod(0o600)
