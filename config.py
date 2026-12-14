from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent


def database_path(root: Path) -> Path:
    settings = dotenv_values(root / ".env")
    value = settings.get("DATABASE_PATH", "database/cnd_automator.db")
    if not value or not value.strip():
        raise ValueError("DATABASE_PATH vazio no .env")
    return root / value
