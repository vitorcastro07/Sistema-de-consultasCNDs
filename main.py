import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from config import ROOT, database_path
from database.database import initialize


def main(root: Path = ROOT) -> None:
    for folder in ("logs", "backups", "credentials", "downloads"):
        (root / folder).mkdir(parents=True, exist_ok=True)

    logger = logging.Logger("cnd", logging.INFO)
    handler = RotatingFileHandler(
        root / "logs/cnd.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    try:
        initialize(database_path(root))
        logger.info("Inicialização local concluída")
    except Exception as error:
        logger.error("Falha na inicialização (%s)", type(error).__name__)
        raise
    finally:
        handler.close()
    print("CND Automator iniciado em modo local. Nenhuma consulta realizada.")


if __name__ == "__main__":
    main()
