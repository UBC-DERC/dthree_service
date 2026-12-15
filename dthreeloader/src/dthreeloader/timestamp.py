from datetime import datetime


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%dT%H%M%S")
