import os
import sqlite3
from pathlib import Path
from typing import Optional


DATABASE_PATH = Path(os.getenv("DATABASE_PATH", "vps.db"))


def get_connection() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_dashboard_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS dashboard_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
                    CHECK (role IN ('user', 'admin')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def get_account_by_email(email: str) -> Optional[sqlite3.Row]:
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT id, username, email, password_hash, role, created_at
            FROM dashboard_accounts
            WHERE email = ?
            """,
            (email.strip().lower(),),
        ).fetchone()


def create_account(
    username: str,
    email: str,
    password_hash: str,
    role: str = "user",
) -> int:
    if role not in {"user", "admin"}:
        raise ValueError("Invalid account role.")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO dashboard_accounts
                (username, email, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (
                username.strip(),
                email.strip().lower(),
                password_hash,
                role,
            ),
        )
        return int(cursor.lastrowid)


def update_account_password(account_id: int, password_hash: str) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE dashboard_accounts
            SET password_hash = ?
            WHERE id = ?
            """,
            (password_hash, account_id),
        )
        return cursor.rowcount == 1
