import os
import re
import subprocess
from pathlib import Path


# Classic LXC CLI backend:
# Uses lxc-info, lxc-start, lxc-stop, lxc-copy and lxc-attach.
# Do not pass arbitrary shell commands to this module.

LXC_BIN = os.getenv("LXC_BIN", "/usr/bin")
LXC_LOG_DIR = Path(os.getenv("LXC_LOG_DIR", "/var/log/lxc"))
COMMAND_TIMEOUT = int(os.getenv("LXC_COMMAND_TIMEOUT", "30"))

_CONTAINER_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}$")


class LXCError(RuntimeError):
    """Raised when an LXC operation fails."""


def _field(record, *names):
    """Read a field from a dict or sqlite3.Row-like record."""
    for name in names:
        try:
            value = record[name]
        except (KeyError, IndexError, TypeError):
            value = getattr(record, name, None)

        if value is not None:
            return value

    return None


def _container_name(vps):
    name = _field(vps, "container_name", "lxc_name", "name")
    if not isinstance(name, str) or not _CONTAINER_NAME_RE.fullmatch(name):
        raise LXCError("VPS record has a missing or invalid container name.")
    return name


def _binary(command):
    """Return the absolute path for an allowed LXC executable."""
    allowed = {
        "lxc-info",
        "lxc-start",
        "lxc-stop",
        "lxc-copy",
        "lxc-attach",
    }

    if command not in allowed:
        raise LXCError("Unsupported LXC operation.")

    return str(Path(LXC_BIN) / command)


def _run(args, timeout=COMMAND_TIMEOUT):
    """Run an argument list without a shell and return stdout."""
    try:
        result = subprocess.run(
            args,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise LXCError("LXC command timed out.") from exc
    except OSError as exc:
        raise LXCError(f"Could not execute LXC command: {exc}") from exc

    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "Unknown LXC error").strip()
        raise LXCError(detail[-1500:])

    return result.stdout.strip()


def get_status(vps):
    name = _container_name(vps)
    output = _run([_binary("lxc-info"), "-n", name])

    for line in output.splitlines():
        if line.strip().lower().startswith("state:"):
            return line.split(":", 1)[1].strip()

    return "unknown"


def get_stats(vps):
    name = _container_name(vps)
    state = get_status(vps)

    stats = {"State": state}

    if state.lower() != "running":
        stats["CPU"] = "Not running"
        stats["Memory"] = "Not running"
        stats["Disk"] = "Not available"
        return stats

    # Read-only commands inside the container.
    memory = _run([
        _binary("lxc-attach"), "-n", name, "--",
        "sh", "-c",
        "awk '/MemTotal/ {t=$2} /MemAvailable/ {a=$2} END "
        "{if(t>0) printf \"%.1f%% (%d/%d MiB)\", "
        "100*(t-a)/t, (t-a)/1024, t/1024; else print \"unknown\"}' "
        "/proc/meminfo",
    ])

    disk = _run([
        _binary("lxc-attach"), "-n", name, "--",
        "df", "-h", "/",
    ])

    cpu = _run([
        _binary("lxc-attach"), "-n", name, "--",
        "sh", "-c",
        "awk '{print $1 \" cores\"}' /proc/cpuinfo | sort -u | tail -n 1",
    ])

    stats["CPU"] = cpu or "unknown"
    stats["Memory"] = memory or "unknown"
    stats["Disk"] = disk or "unknown"
    return stats


def get_uptime(vps):
    name = _container_name(vps)

    if get_status(vps).lower() != "running":
        return "Not running"

    return _run([
        _binary("lxc-attach"), "-n", name, "--",
        "uptime", "-p",
    ])


def get_processes(vps):
    name = _container_name(vps)

    if get_status(vps).lower() != "running":
        return "VPS is not running."

    return _run([
        _binary("lxc-attach"), "-n", name, "--",
        "ps", "-eo", "pid,comm,%cpu,%mem",
        "--sort=-%cpu",
    ])


def get_logs(vps, lines=30):
    name = _container_name(vps)

    if not isinstance(lines, int) or not 1 <= lines <= 100:
        raise LXCError("Log line count must be between 1 and 100.")

    log_path = (LXC_LOG_DIR / f"{name}.log").resolve()

    # Ensure the resolved path stays inside the configured log directory.
    base = LXC_LOG_DIR.resolve()
    if log_path.parent != base:
        raise LXCError("Invalid container log path.")

    if not log_path.is_file():
        return "No LXC log file found."

    try:
        with log_path.open("r", encoding="utf-8", errors="replace") as log_file:
            return "".join(log_file.readlines()[-lines:])
    except OSError as exc:
        raise LXCError(f"Could not read container log: {exc}") from exc


def restart(vps):
    name = _container_name(vps)

    if get_status(vps).lower() == "running":
        _run([
            _binary("lxc-stop"), "-n", name,
            "--timeout", "20",
        ])

    _run([
        _binary("lxc-start"), "-n", name,
        "-d",
    ])

    return name


def clone(vps, new_name=None):
    source = _container_name(vps)

    if new_name is None or not new_name.strip():
        new_name = f"{source}-clone"

    new_name = new_name.strip()

    if not _CONTAINER_NAME_RE.fullmatch(new_name):
        raise LXCError(
            "Clone name must be 1–64 characters: letters, numbers, dot, "
            "underscore or hyphen; it must start with a letter or number."
        )

    if new_name == source:
        raise LXCError("Clone name must differ from the source VPS name.")

    # lxc-copy accepts names as separate arguments; no shell is used.
    _run([
        _binary("lxc-copy"),
        "-n", source,
        "-N", new_name,
    ])

    return new_name
