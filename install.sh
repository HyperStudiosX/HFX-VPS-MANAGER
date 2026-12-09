#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

if [[ "${EUID}" -ne 0 ]]; then
    echo "Please run this installer as root: sudo bash install.sh" >&2
    exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 is required. Install it first." >&2
    exit 1
fi

if ! command -v lxc >/dev/null 2>&1; then
    echo "LXC is required. Install and configure LXC first." >&2
    exit 1
fi

if [[ ! -f "${PROJECT_DIR}/requirements.txt" ]]; then
    echo "Missing requirements.txt in ${PROJECT_DIR}" >&2
    exit 1
fi

python3 -m venv "${PROJECT_DIR}/.venv"
"${PROJECT_DIR}/.venv/bin/python" -m pip install --upgrade pip
"${PROJECT_DIR}/.venv/bin/pip" install -r "${PROJECT_DIR}/requirements.txt"

if [[ -f "${PROJECT_DIR}/.env.example" && ! -f "${PROJECT_DIR}/.env" ]]; then
    cp "${PROJECT_DIR}/.env.example" "${PROJECT_DIR}/.env"
    chmod 600 "${PROJECT_DIR}/.env"
    echo "Created .env from .env.example. Review it before running the bot."
fi

echo
echo "Dependencies installed."
echo "Review .env and the project README before starting any services."
