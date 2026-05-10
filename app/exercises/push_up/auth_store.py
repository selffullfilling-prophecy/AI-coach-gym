from __future__ import annotations

from pathlib import Path
import hashlib
import hmac
import os
import secrets
import sqlite3

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[3]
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
        _ensure_user_columns(conn)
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


def create_user(username: str, password: str, role: str = "user", email: str = "") -> dict:
    username = _normalize_username(username)
    clean_email = email.strip().lower()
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
                """
                INSERT INTO users (
                    username, password_hash, role, email, display_name, auth_provider
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (username, hash_password(password), role, clean_email or (username if "@" in username else ""), username, "password"),
            )
            conn.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError("Tên đăng nhập đã tồn tại.") from exc
    return get_user_by_username(username) or {"username": username, "role": role}


def authenticate(username: str, password: str) -> dict | None:
    username = _normalize_username(username)
    init_auth_db()
    with _connect() as conn:
        row = conn.execute(
            _USER_SELECT_SQL + " WHERE username = ? OR email = ?",
            (username, username),
        ).fetchone()
    if not row or not verify_password(password, row["password_hash"]):
        return None
    return _row_to_user(row)


def get_or_create_google_user(
    *,
    google_sub: str,
    email: str,
    display_name: str = "",
    avatar_url: str = "",
) -> dict:
    init_auth_db()
    clean_sub = google_sub.strip()
    clean_email = email.strip().lower()
    if not clean_sub:
        raise ValueError("Google account id is missing.")
    if not clean_email:
        raise ValueError("Google email is missing.")

    with _connect() as conn:
        existing = conn.execute(_USER_SELECT_SQL + " WHERE google_sub = ?", (clean_sub,)).fetchone()
        if existing:
            conn.execute(
                """
                UPDATE users
                SET email = ?, display_name = ?, avatar_url = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (clean_email, display_name.strip(), avatar_url.strip(), existing["id"]),
            )
            conn.commit()
            row = conn.execute(_USER_SELECT_SQL + " WHERE id = ?", (existing["id"],)).fetchone()
            return _row_to_user(row)

        existing_email = conn.execute(_USER_SELECT_SQL + " WHERE email = ?", (clean_email,)).fetchone()
        if existing_email:
            conn.execute(
                """
                UPDATE users
                SET google_sub = ?, display_name = ?, avatar_url = ?, auth_provider = 'google', updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (clean_sub, display_name.strip(), avatar_url.strip(), existing_email["id"]),
            )
            conn.commit()
            row = conn.execute(_USER_SELECT_SQL + " WHERE id = ?", (existing_email["id"],)).fetchone()
            return _row_to_user(row)

        username = _unique_google_username(conn, clean_email)
        conn.execute(
            """
            INSERT INTO users (
                username, password_hash, role, email, display_name, avatar_url,
                auth_provider, google_sub
            )
            VALUES (?, ?, 'user', ?, ?, ?, 'google', ?)
            """,
            (username, "", clean_email, display_name.strip() or username, avatar_url.strip(), clean_sub),
        )
        conn.commit()
        row = conn.execute(_USER_SELECT_SQL + " WHERE username = ?", (username,)).fetchone()
        return _row_to_user(row)


def get_user_by_username(username: str) -> dict | None:
    init_auth_db()
    with _connect() as conn:
        row = conn.execute(_USER_SELECT_SQL + " WHERE username = ?", (_normalize_username(username),)).fetchone()
    return _row_to_user(row) if row else None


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
    if not password_hash:
        return False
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


_USER_SELECT_SQL = """
SELECT
    id,
    username,
    password_hash,
    role,
    COALESCE(email, '') AS email,
    COALESCE(display_name, '') AS display_name,
    COALESCE(avatar_url, '') AS avatar_url,
    COALESCE(auth_provider, 'password') AS auth_provider,
    COALESCE(google_sub, '') AS google_sub
FROM users
"""


def _ensure_user_columns(conn: sqlite3.Connection) -> None:
    existing_columns = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(users)").fetchall()
    }
    migrations = {
        "email": "ALTER TABLE users ADD COLUMN email TEXT NOT NULL DEFAULT ''",
        "display_name": "ALTER TABLE users ADD COLUMN display_name TEXT NOT NULL DEFAULT ''",
        "avatar_url": "ALTER TABLE users ADD COLUMN avatar_url TEXT NOT NULL DEFAULT ''",
        "auth_provider": "ALTER TABLE users ADD COLUMN auth_provider TEXT NOT NULL DEFAULT 'password'",
        "google_sub": "ALTER TABLE users ADD COLUMN google_sub TEXT NOT NULL DEFAULT ''",
        "updated_at": "ALTER TABLE users ADD COLUMN updated_at TEXT NOT NULL DEFAULT ''",
    }
    for column, statement in migrations.items():
        if column not in existing_columns:
            conn.execute(statement)
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_nonempty ON users(email) WHERE email <> ''")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_google_sub_nonempty ON users(google_sub) WHERE google_sub <> ''")


def _unique_google_username(conn: sqlite3.Connection, email: str) -> str:
    base = _normalize_username(email.split("@", 1)[0]) or "google-user"
    candidate = base
    index = 2
    while conn.execute("SELECT 1 FROM users WHERE username = ?", (candidate,)).fetchone():
        candidate = f"{base}-{index}"
        index += 1
    return candidate


def _row_to_user(row: sqlite3.Row) -> dict:
    return {
        "username": row["username"],
        "role": row["role"],
        "email": row["email"] or "",
        "display_name": row["display_name"] or row["username"],
        "avatar_url": row["avatar_url"] or "",
        "auth_provider": row["auth_provider"] or "password",
    }
