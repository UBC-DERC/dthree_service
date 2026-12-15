import os
from pathlib import Path

from dotenv import load_dotenv

from .timestamp import timestamp

load_dotenv()


def readKeys(key_name: str) -> str:
    test_key = os.getenv(key=key_name)
    if not test_key:
        raise ValueError(f"Environment variable '{key_name}' is not set")
    return test_key


CONNECTION: str = readKeys("CONNECT")
OUTPUT_PATH: Path = Path(readKeys("OUTPUT"))
BIOPORTAL_API_KEY: str = readKeys("BIOPORTAL_API_KEY")

TIMESTAMP: str = timestamp()

ctx = {
    "connection": CONNECTION,
    "output": OUTPUT_PATH,
    "api_key": BIOPORTAL_API_KEY,
    "timestamp": TIMESTAMP,
}
