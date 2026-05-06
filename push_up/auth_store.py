from __future__ import annotations

from pathlib import Path
import hashlib
import hmac
import os
import secrets
import sqlite3

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "app.db"
PBKDF2_ITERATIONS = 240_000

load_dotenv()


def init_auth_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'admin')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    seed_admin_from_env()


def seed_admin_from_env() -> None:
    username = os.getenv("ADMIN_USERNAME", "admin").strip() or "admin"
    password = (
        os.getenv("ADMIN_PASSWORD", "").strip()
        or os.getenv("ADMIN_ACCESS_CODE", "").strip()
    )
    if not password:
        return

    with _connect() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        if existing:
            return
        conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, hash_password(password), "admin"),
        )
        conn.commit()


def create_user(username: str, password: str, role: str = "user") -> dict:
    username = _normalize_username(username)
    if role not in {"user", "admin"}:
        raise ValueError("Vai trò không hợp lệ.")
    if len(username) < 3:
        raise ValueError("Tên đăng nhập cần ít nhất 3 ký tự.")
    if len(password) < 6:
        raise ValueError("Mật khẩu cần ít nhất 6 ký tự.")

    init_auth_db()
    try:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, hash_password(password), role),
            )
            conn.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError("Tên đăng nhập đã tồn tại.") from exc
    return {"username": username, "role": role}


def authenticate(username: str, password: str) -> dict | None:
    username = _normalize_username(username)
    init_auth_db()
    with _connect() as conn:
        row = conn.execute(
            "SELECT username, password_hash, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    if not row or not verify_password(password, row["password_hash"]):
        return None
    return {"username": row["username"], "role": row["role"]}


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PBKDF2_ITERATIONS,
    ).hex()
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${digest}"


def verify_password(password: str, password_hash: str) -> bool:
    try:
        scheme, iterations, salt, expected = password_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iterations),
        ).hex()
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(digest, expected)


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _normalize_username(username: str) -> str:
    return username.strip().lower()
