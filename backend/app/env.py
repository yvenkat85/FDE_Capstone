"""Load backend/.env into process environment. Values are never logged."""

from __future__ import annotations

import os
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parents[1] / ".env"


def load_backend_env(path: Path | None = None) -> None:
    env_path = path or ENV_PATH
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8-sig").splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#") or "=" not in raw:
            continue
        if raw.lower().startswith("export "):
            raw = raw[7:].strip()
        key, _, value = raw.partition("=")
        name = key.strip()
        if not name:
            continue
        if os.environ.get(name, "").strip():
            continue
        os.environ[name] = value.strip().strip('"').strip("'")
