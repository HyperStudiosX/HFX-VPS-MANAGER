"""Read-only LXC network inspection helpers.

Network creation, deletion, and configuration changes are intentionally
not exposed here; those operations can disrupt the host or other containers.
"""

from __future__ import annotations

import re
import shutil
import subprocess


_NETWORK_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,62}$")
_CONTAINER_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9-]{1,30}$")


class NetworkingError(RuntimeError):
    """Raised when an LXC network inspection fails."""


def _run_lxc(arguments: list[str], timeout: int = 60) -> str:
    if shutil.which("lxc") is None:
        raise NetworkingError("The 'lxc' command is not installed or not in PATH.")

    try:
        result = subprocess.run(
            ["lxc", *arguments],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise NetworkingError("LXC network command timed out.") from exc
    except OSError as exc:
        raise NetworkingError(f"Unable to execute LXC: {exc}") from exc

    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or "Unknown LXC error"
        raise NetworkingError(message)

    return result.stdout.strip()


def list_networks() -> str:
    """Return the configured LXC networks."""
    return _run_lxc(["network", "list"])


def show_network(network_name: str) -> str:
    """Show configuration for a named LXC network."""
    if not _NETWORK_NAME_PATTERN.fullmatch(network_name):
        raise ValueError("Invalid LXC network name.")

    return _run_lxc(["network", "show", network_name])


def container_network_info(container_name: str) -> str:
    """Return information about a container, including its network details."""
    if not _CONTAINER_NAME_PATTERN.fullmatch(container_name):
        raise ValueError("Invalid container name.")

    return _run_lxc(["info", container_name])
