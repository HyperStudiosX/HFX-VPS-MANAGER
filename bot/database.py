
import sqlite3
from pathlib import Path
from contextlib import contextmanager

from bot.config import DATABASE_PATH


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def initialize_database():
    """Create database and required tables."""

    database_file = Path(DATABASE_PATH)
    database_file.parent.mkdir(parents=True, exist_ok=True)

    with get_connection() as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                discord_id INTEGER PRIMARY KEY,
                username TEXT NOT NULL DEFAULT '',
                is_admin INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS vps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                container_name TEXT NOT NULL UNIQUE,
                display_name TEXT NOT NULL,
                os_name TEXT NOT NULL DEFAULT 'ubuntu',
                os_release TEXT NOT NULL DEFAULT '24.04',
                cpu INTEGER NOT NULL DEFAULT 1,
                ram_mb INTEGER NOT NULL DEFAULT 1024,
                disk_gb INTEGER NOT NULL DEFAULT 10,
                status TEXT NOT NULL DEFAULT 'stopped',
                ipv4 TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (owner_id)
                    REFERENCES users(discord_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS shared_access (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vps_id INTEGER NOT NULL,
                owner_id INTEGER NOT NULL,
                shared_user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(vps_id, shared_user_id),

                FOREIGN KEY (vps_id)
                    REFERENCES vps(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS invites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                inviter_id INTEGER NOT NULL,
                invite_code TEXT NOT NULL UNIQUE,
                invited_user_id INTEGER UNIQUE,
                verified INTEGER NOT NULL DEFAULT 0,
                reward_claimed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vps_id INTEGER NOT NULL,
                snapshot_name TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(vps_id, snapshot_name),

                FOREIGN KEY (vps_id)
                    REFERENCES vps(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS port_forwards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vps_id INTEGER NOT NULL,
                owner_id INTEGER NOT NULL,
                host_port INTEGER NOT NULL,
                container_port INTEGER NOT NULL,
                protocol TEXT NOT NULL DEFAULT 'tcp',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(host_port, protocol),

                FOREIGN KEY (vps_id)
                    REFERENCES vps(id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_vps_owner
                ON vps(owner_id);

            CREATE INDEX IF NOT EXISTS idx_shared_user
                ON shared_access(shared_user_id);

            CREATE INDEX IF NOT EXISTS idx_snapshots_vps
                ON snapshots(vps_id);
        """)


# ============================================================
# CONNECTION MANAGEMENT
# ============================================================

@contextmanager
def get_connection():
    """Open a database connection with automatic cleanup."""

    connection = sqlite3.connect(
        str(DATABASE_PATH),
        timeout=30
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


# ============================================================
# USER MANAGEMENT
# ============================================================

def add_user(discord_id: int, username: str, is_admin: bool = False):
    """Create or update a Discord user."""

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO users (
                discord_id,
                username,
                is_admin
            )
            VALUES (?, ?, ?)

            ON CONFLICT(discord_id)
            DO UPDATE SET
                username = excluded.username,
                is_admin = excluded.is_admin
        """, (
            discord_id,
            username,
            int(is_admin)
        ))


def get_user(discord_id: int):
    """Get a user by Discord ID."""

    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM users
            WHERE discord_id = ?
        """, (discord_id,)).fetchone()


def is_admin(discord_id: int) -> bool:
    """Check whether a user is an administrator."""

    user = get_user(discord_id)

    return bool(user and user["is_admin"])


# ============================================================
# VPS MANAGEMENT
# ============================================================

def add_vps(
    owner_id: int,
    container_name: str,
    display_name: str,
    os_name: str = "ubuntu",
    os_release: str = "24.04",
    cpu: int = 1,
    ram_mb: int = 1024,
    disk_gb: int = 10
):
    """Register a VPS in the database."""

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO vps (
                owner_id,
                container_name,
                display_name,
                os_name,
                os_release,
                cpu,
                ram_mb,
                disk_gb
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            owner_id,
            container_name,
            display_name,
            os_name,
            os_release,
            cpu,
            ram_mb,
            disk_gb
        ))

        return cursor.lastrowid


def get_vps(vps_id: int):
    """Get a VPS by database ID."""

    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM vps
            WHERE id = ?
        """, (vps_id,)).fetchone()


def get_user_vps(discord_id: int):
    """List VPS instances owned by a user."""

    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM vps
            WHERE owner_id = ?
            ORDER BY id
        """, (discord_id,)).fetchall()


def get_all_vps():
    """List all VPS instances."""

    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM vps
            ORDER BY id
        """).fetchall()


def update_vps_status(vps_id: int, status: str):
    """Update VPS status."""

    with get_connection() as connection:
        connection.execute("""
            UPDATE vps
            SET status = ?
            WHERE id = ?
        """, (status, vps_id))


def delete_vps_record(vps_id: int):
    """Delete a VPS database record."""

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM vps
            WHERE id = ?
        """, (vps_id,))


# ============================================================
# SHARED ACCESS
# ============================================================

def share_vps(
    vps_id: int,
    owner_id: int,
    shared_user_id: int
):
    """Grant another user access to a VPS."""

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO shared_access (
                vps_id,
                owner_id,
                shared_user_id
            )
            VALUES (?, ?, ?)

            ON CONFLICT(vps_id, shared_user_id)
            DO NOTHING
        """, (
            vps_id,
            owner_id,
            shared_user_id
        ))


def revoke_vps_access(
    vps_id: int,
    shared_user_id: int
):
    """Revoke shared VPS access."""

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM shared_access
            WHERE vps_id = ?
              AND shared_user_id = ?
        """, (
            vps_id,
            shared_user_id
        ))


def get_shared_vps(discord_id: int):
    """List VPS instances shared with a user."""

    with get_connection() as connection:
        return connection.execute("""
            SELECT vps.*
            FROM vps
            INNER JOIN shared_access
                ON shared_access.vps_id = vps.id
            WHERE shared_access.shared_user_id = ?
            ORDER BY vps.id
        """, (discord_id,)).fetchall()


def can_manage_vps(discord_id: int, vps_id: int) -> bool:
    """Check ownership or shared access."""

    if is_admin(discord_id):
        return True

    with get_connection() as connection:
        result = connection.execute("""
            SELECT 1
            FROM vps
            WHERE id = ?
              AND owner_id = ?

            UNION

            SELECT 1
            FROM shared_access
            WHERE vps_id = ?
              AND shared_user_id = ?
        """, (
            vps_id,
            discord_id,
            vps_id,
            discord_id
        )).fetchone()

        return result is not None


# ============================================================
# SNAPSHOT RECORDS
# ============================================================

def add_snapshot(vps_id: int, snapshot_name: str):
    """Register a snapshot."""

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO snapshots (
                vps_id,
                snapshot_name
            )
            VALUES (?, ?)
        """, (
            vps_id,
            snapshot_name
        ))


def get_snapshots(vps_id: int):
    """List snapshots belonging to a VPS."""

    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM snapshots
            WHERE vps_id = ?
            ORDER BY created_at DESC
        """, (vps_id,)).fetchall()


def delete_snapshot_record(
    vps_id: int,
    snapshot_name: str
):
    """Delete a snapshot database record."""

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM snapshots
            WHERE vps_id = ?
              AND snapshot_name = ?
        """, (
            vps_id,
            snapshot_name
        ))


# ============================================================
# PORT FORWARDING
# ============================================================

def add_port_forward(
    vps_id: int,
    owner_id: int,
    host_port: int,
    container_port: int,
    protocol: str = "tcp"
):
    """Register a port forward."""

    protocol = protocol.lower()

    if protocol not in ("tcp", "udp"):
        raise ValueError("Protocol must be tcp or udp")

    if not (1 <= host_port <= 65535):
        raise ValueError("Invalid host port")

    if not (1 <= container_port <= 65535):
        raise ValueError("Invalid container port")

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO port_forwards (
                vps_id,
                owner_id,
                host_port,
                container_port,
                protocol
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            vps_id,
            owner_id,
            host_port,
            container_port,
            protocol
        ))

        return cursor.lastrowid


def get_vps_ports(vps_id: int):
    """List port forwards for a VPS."""

    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM port_forwards
            WHERE vps_id = ?
            ORDER BY host_port
        """, (vps_id,)).fetchall()


def delete_port_forward(port_id: int):
    """Delete a port forward database record."""

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM port_forwards
            WHERE id = ?
        """, (port_id,))


# ============================================================
# DATABASE STARTUP
# ============================================================

if __name__ == "__main__":
    initialize_database()
    print("HFX VPS MANAGER database initialized.")
