import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


logs_dir = Path.cwd() / "logs"
logs_dir.mkdir(parents=True, exist_ok=True)
log_file_path = logs_dir / "satquery.log"

logger = logging.getLogger("satquery")
logger.setLevel(logging.INFO)

if not logger.handlers:
    formatter = logging.Formatter("[%(asctime)s] %(lineno)d %(name)s - %(levelname)s - %(message)s")
    file_handler = RotatingFileHandler(
        str(log_file_path),
        maxBytes=10 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(lineno)d %(name)s - %(levelname)s - %(message)s",
    handlers=[logger.handlers[0], logger.handlers[1]],
    force=True,
)
