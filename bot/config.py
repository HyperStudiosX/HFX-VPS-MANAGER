
import os
from pathlib import Path

from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from project root
ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE)


def get_env(name: str, default: str = "") -> str:
    """Read an environment variable."""
    return os.getenv(name, default).strip()


def get_bool(name: str, default: bool = False) -> bool:
    """Read a boolean environment variable."""
    value = get_env(name, str(default)).lower()
    return value in ("true", "1", "yes", "on")


def get_int(name: str, default: int) -> int:
    """Read an integer environment variable."""
    try:
        return int(get_env(name, str(default)))
    except ValueError:
        return default


# ============================================================
# DISCORD BOT
# ============================================================

BOT_TOKEN = get_env("BOT_TOKEN")
BOT_PREFIX = get_env("BOT_PREFIX", "$")
BOT_NAME = get_env("BOT_NAME", "HFX VPS MANAGER")

ADMIN_ID = get_int("ADMIN_ID", 0)
GUILD_ID = get_int("GUILD_ID", 0)


# ============================================================
# WEB PANEL
# ============================================================

PANEL_HOST = get_env("PANEL_HOST", "127.0.0.1")
PANEL_PORT = get_int("PANEL_PORT", 8000)

PANEL_SECRET_KEY = get_env("PANEL_SECRET_KEY")
PANEL_URL = get_env(
    "PANEL_URL",
    f"http://{PANEL_HOST}:{PANEL_PORT}"
)


# ============================================================
# DATABASE
# ============================================================

DATABASE_PATH = Path(
    get_env(
        "DATABASE_PATH",
        str(BASE_DIR / "data" / "hfx_vps_manager.db")
    )
)

if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = BASE_DIR / DATABASE_PATH


# ============================================================
# LXC CONFIGURATION
# ============================================================

LXC_ENABLED = get_bool("LXC_ENABLED", True)

LXC_HOST = get_env("LXC_HOST", "localhost")
LXC_STORAGE_POOL = get_env("LXC_STORAGE_POOL", "default")
LXC_NETWORK = get_env("LXC_NETWORK", "lxcbr0")

DEFAULT_OS = get_env("DEFAULT_OS", "ubuntu")
DEFAULT_OS_RELEASE = get_env("DEFAULT_OS_RELEASE", "24.04")


# ============================================================
# DEFAULT VPS RESOURCES
# ============================================================

DEFAULT_VPS_CPU = get_int("DEFAULT_VPS_CPU", 1)
DEFAULT_VPS_RAM_MB = get_int("DEFAULT_VPS_RAM_MB", 1024)
DEFAULT_VPS_DISK_GB = get_int("DEFAULT_VPS_DISK_GB", 10)


# ============================================================
# RESOURCE LIMITS
# ============================================================

MAX_VPS_PER_USER = get_int("MAX_VPS_PER_USER", 3)

MAX_VPS_CPU = get_int("MAX_VPS_CPU", 4)
MAX_VPS_RAM_MB = get_int("MAX_VPS_RAM_MB", 8192)
MAX_VPS_DISK_GB = get_int("MAX_VPS_DISK_GB", 100)


# ============================================================
# SECURITY
# ============================================================

REGISTRATION_ENABLED = get_bool(
    "REGISTRATION_ENABLED",
    False
)

REQUIRE_DISCORD_VERIFICATION = get_bool(
    "REQUIRE_DISCORD_VERIFICATION",
    True
)


# ============================================================
# LOGGING
# ============================================================

LOG_LEVEL = get_env("LOG_LEVEL", "INFO").upper()

LOG_FILE = Path(
    get_env(
        "LOG_FILE",
        str(BASE_DIR / "logs" / "hfx-vps-manager.log")
    )
)

if not LOG_FILE.is_absolute():
    LOG_FILE = BASE_DIR / LOG_FILE


# ============================================================
# CONFIGURATION VALIDATION
# ============================================================

def validate_config():
    """Validate essential configuration before startup."""

    errors = []

    if not BOT_TOKEN:
        errors.append("BOT_TOKEN is missing from .env")

    if ADMIN_ID <= 0:
        errors.append("ADMIN_ID must be a valid Discord user ID")

    if not BOT_PREFIX:
        errors.append("BOT_PREFIX cannot be empty")

    if not PANEL_SECRET_KEY:
        errors.append("PANEL_SECRET_KEY is missing from .env")

    if PANEL_PORT < 1 or PANEL_PORT > 65535:
        errors.append("PANEL_PORT must be between 1 and 65535")

    if DEFAULT_VPS_CPU < 1:
        errors.append("DEFAULT_VPS_CPU must be at least 1")

    if DEFAULT_VPS_RAM_MB < 256:
        errors.append("DEFAULT_VPS_RAM_MB must be at least 256")

    if DEFAULT_VPS_DISK_GB < 1:
        errors.append("DEFAULT_VPS_DISK_GB must be at least 1")

    if MAX_VPS_PER_USER < 1:
        errors.append("MAX_VPS_PER_USER must be at least 1")

    if errors:
        raise RuntimeError(
            "HFX VPS MANAGER configuration errors:\n- "
            + "\n- ".join(errors)
        )


# Validate when this module is imported
validate_config()
