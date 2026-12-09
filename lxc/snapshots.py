"""Controlled LXC snapshot operations."""

from __future__ import annotations

import re
import shutil
import subprocess


_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9-]{1,30}$")


class SnapshotError(RuntimeError):
    """Raised when an LXC snapshot operation fails."""


def _validate_name(value: str, label: str) -> str:
    if not _NAME_PATTERN.fullmatch(value):
        raise ValueError(
            f"{label} must be 2–31 characters and contain only "
            "letters, numbers, and hyphens."
        )
    return value


def _run_lxc(arguments: list[str], timeout: int = 180) -> str:
    if shutil.which("lxc") is None:
        raise SnapshotError("The 'lxc' command is not installed or not in PATH.")

    try:
        result = subprocess.run(
            ["lxc", *arguments],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise SnapshotError("LXC snapshot command timed out.") from exc
    except OSError as exc:
        raise SnapshotError(f"Unable to execute LXC: {exc}") from exc

    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or "Unknown LXC error"
        raise SnapshotError(message)

    return result.stdout.strip()


def create_snapshot(container: str, snapshot: str) -> str:
    """Create a snapshot for a container."""
    _validate_name(container, "Container name")
    _validate_name(snapshot, "Snapshot name")
    return _run_lxc(["snapshot", container, snapshot], timeout=300)


def list_snapshots(container: str) -> str:
    """List snapshots belonging to a container."""
    _validate_name(container, "Container name")
    return _run_lxc(["snapshot", "list", container])


def restore_snapshot(container: str, snapshot: str) -> str:
    """Restore a container from a named snapshot.

    This changes the container's current state. The caller must verify
    authorization and obtain confirmation before invoking it.
    """
    _validate_name(container, "Container name")
    _validate_name(snapshot, "Snapshot name")
    return _run_lxc(["snapshot", "restore", container, snapshot], timeout=300)


def delete_snapshot(container: str, snapshot: str) -> str:
    """Delete a named snapshot.

    The caller must verify authorization and obtain confirmation first.
    """
    _validate_name(container, "Container name")
    _validate_name(snapshot, "Snapshot name")
    return _run_lxc(["snapshot", "delete", container, snapshot], timeout=180)
