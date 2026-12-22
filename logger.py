import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from dotenv import load_dotenv
from pathlib import Path

_ENV_FILE = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=_ENV_FILE, override=True)

_LOG_LEVEL   = os.getenv("LOG_LEVEL", "INFO").upper()
_LOG_FORMAT  = os.getenv("LOG_FORMAT", "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
_LOG_FILE    = os.getenv("LOG_FILE")          # e.g. logs/mcp.log — if set, log to file
_MAX_BYTES   = int(os.getenv("LOG_MAX_BYTES", str(5 * 1024 * 1024)))   # default 5 MB
_BACKUP_COUNT = int(os.getenv("LOG_BACKUP_COUNT", "3"))

# Resolve LOG_FILE relative to the project root (where logger.py lives),
# not the current working directory of the process.
_PROJECT_ROOT = Path(__file__).parent
if _LOG_FILE:
    _LOG_FILE = str(_PROJECT_ROOT / _LOG_FILE)

_formatter = logging.Formatter(_LOG_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")
_root = logging.getLogger()
_root.setLevel(_LOG_LEVEL)

if not _root.handlers:
    if _LOG_FILE:
        Path(_LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
        _handler = RotatingFileHandler(
            _LOG_FILE,
            maxBytes=_MAX_BYTES,
            backupCount=_BACKUP_COUNT,
            encoding="utf-8",
        )
    else:
        # stdio servers must never write to stdout — stderr is safe for non-stdio processes
        _handler = logging.StreamHandler(sys.stderr)

    _handler.setFormatter(_formatter)
    _root.addHandler(_handler)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
