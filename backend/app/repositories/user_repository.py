from __future__ import annotations

import hashlib
import hmac
import os

from app.database import connection
from app.models.user import User


ITERATIONS = 210_000


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations, salt, expected = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt), int(iterations)
        ).hex()
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


class UserRepository:
    def init_schema(self) -> None:
        with connection() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'USER',
                    first_login INTEGER NOT NULL DEFAULT 1,
                    active INTEGER NOT NULL DEFAULT 1
                )
                """
            )
            exists = db.execute("SELECT 1 FROM users WHERE username = 'admin'").fetchone()
            if not exists:
                db.execute(
                    "INSERT INTO users(username,password_hash,role,first_login,active) VALUES(?,?,?,?,?)",
                    ("admin", hash_password("0000"), "ADMIN", 1, 1),
                )

    def get_by_username(self, username: str) -> User | None:
        with connection() as db:
            row = db.execute(
                "SELECT id,username,password_hash,role,first_login,active FROM users WHERE username = ?",
                (username,),
            ).fetchone()
        return User(**dict(row)) if row else None

    def authenticate(self, username: str, password: str) -> User | None:
        user = self.get_by_username(username)
        if not user or not user.active or not verify_password(password, user.password_hash):
            return None
        return user

    def change_password(self, username: str, password: str) -> bool:
        with connection() as db:
            cursor = db.execute(
                "UPDATE users SET password_hash=?, first_login=0 WHERE username=?",
                (hash_password(password), username),
            )
        return cursor.rowcount == 1

    def upsert_identities(self, users: list[dict]) -> int:
        with connection() as db:
            for user in users:
                db.execute(
                    """
                    INSERT INTO users(username,password_hash,role,first_login,active)
                    VALUES(?,?,?,?,?)
                    ON CONFLICT(username) DO UPDATE SET
                        role=excluded.role,
                        active=excluded.active
                    """,
                    (
                        str(user["username"]),
                        hash_password(str(user.get("initial_password", "0000"))),
                        str(user.get("role", "USER")),
                        1,
                        1 if user.get("active", True) else 0,
                    ),
                )
        return len(users)
