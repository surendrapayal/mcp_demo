from pathlib import Path

from dotenv import load_dotenv
from logger import get_logger

load_dotenv(dotenv_path=Path(__file__).parent / ".env", override=True)
log = get_logger("main")


def main():
    log.info("MCP Demo started")


if __name__ == "__main__":
    main()
