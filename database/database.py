import sqlite3
from contextlib import closing
from pathlib import Path


def initialize(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS execucoes (
                id INTEGER PRIMARY KEY,
                criado_em_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                evento TEXT NOT NULL
            )
        """)
        db.execute("INSERT INTO execucoes (evento) VALUES (?)", ("inicializacao",))
