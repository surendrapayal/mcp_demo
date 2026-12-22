from dotenv import load_dotenv
from logger import get_logger

load_dotenv()
log = get_logger("main")


def main():
    log.info("MCP Demo started")


if __name__ == "__main__":
    main()
