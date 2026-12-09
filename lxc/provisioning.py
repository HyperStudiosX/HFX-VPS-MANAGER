"""Controlled LXC container provisioning helpers.

This module deliberately does not accept arbitrary shell commands from users.
Callers should validate permissions, resource limits, and container names
before invoking these functions.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from typing import Sequence


CONTAINER_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9-]{1,30}$")


class ProvisioningError(RuntimeError):
    """Raised when a controlled LXC operation fails."""


@dataclass(frozen=True)
class ImageSpec:
    remote: str
    image: str


def validate_container_name(name: str) -> str:
    """Validate a container name and return it unchanged."""
    if not CONTAINER_NAME_PATTERN.fullmatch(name):
        raise ValueError(
            "Container name must be 2–31 characters and contain only "
            "letters, numbers, and hyphens; it must start with a letter or number."
        )
    return name


def _run_lxc(arguments: Sequence[str], timeout: int = 180) -> str:
    """Run an LXC command using an argument list, never a shell."""
    if shutil.which("lxc") is None:
        raise ProvisioningError("The 'lxc' command is not installed or not in PATH.")

    command = ["lxc", *arguments]

    try:
        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise ProvisioningError("LXC command timed out.") from exc
    except OSError as exc:
        raise ProvisioningError(f"Unable to execute LXC: {exc}") from exc

    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or "Unknown LXC error"
        raise ProvisioningError(message)

    return result.stdout.strip()


def create_container(
    name: str,
    image: ImageSpec,
    *,
    start: bool = False,
) -> str:
    """Create a container from a configured image.

    The image remote and image name should come from trusted configuration,
    not directly from a Discord or dashboard request.
    """
    validate_container_name(name)

    if not image.remote or not image.image:
        raise ValueError("Image remote and image must be configured.")

    output = _run_lxc(
        [
            "init",
            f"{image.remote}:{image.image}",
            name,
        ],
        timeout=300,
    )

    if start:
        start_container(name)

    return output


def start_container(name: str) -> str:
    """Start an existing container."""
    validate_container_name(name)
    return _run_lxc(["start", name])


def stop_container(name: str) -> str:
    """Stop an existing container."""
    validate_container_name(name)
    return _run_lxc(["stop", name], timeout=180)


def delete_container(name: str) -> str:
    """Force-delete a container after the caller has verified authorization."""
    validate_container_name(name)
    return _run_lxc(["delete", name, "--force"], timeout=180)


def container_info(name: str) -> str:
    """Return LXC information for a container."""
    validate_container_name(name)
    return _run_lxc(["info", name])
