import argparse
import os
from pathlib import Path

from dotenv import load_dotenv

from .loaders import LOADERS
from .timestamp import timestamp


def read_keys(key_name: str) -> str:
    load_dotenv()
    test_key = os.getenv(key=key_name)
    if not test_key:
        raise ValueError(f"Environment variable '{key_name}' is not set")
    return test_key


def build_ctx() -> dict:
    CONNECTION: str = read_keys("CONNECT")
    OUTPUT_PATH: Path = Path(read_keys("OUTPUT_PATH"))
    BIOPORTAL_API_KEY: str = read_keys("BIOPORTAL_API_KEY")
    SOURCE_PATH: Path = Path(read_keys("SOURCE_PATH"))
    TIMESTAMP: str = timestamp()

    output_path: Path = OUTPUT_PATH / TIMESTAMP
    output_path.mkdir(parents=True, exist_ok=True)

    if not SOURCE_PATH.is_dir():
        raise FileNotFoundError(SOURCE_PATH)

    ctx = {
        "connection": CONNECTION,
        "output": output_path,
        "source": SOURCE_PATH,
        "api_key": BIOPORTAL_API_KEY,
        "timestamp": TIMESTAMP,
    }
    return ctx


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dthreeloader",
        description="Load data into the dthree database for eventual use.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List all available loaders.")
    run = sub.add_parser("run", help="Run the data loading process.")
    which = run.add_mutually_exclusive_group(required=True)
    which.add_argument(
        "names", nargs="*", default=[], help="Loaders to run, by name (e.g. breeds)."
    )
    which.add_argument(
        "--all", action="store_true", help="Run every loader in registry order."
    )
    run.add_argument(
        "--dry-run", action="store_true", help="Don't write to the database."
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI. Returns the process exit code (0 success, 1 on validation failure)."""

    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command == "list":
        for name, mod in LOADERS.items():
            reqs = ", ".join(mod.REQUIRES) or "-"
            print(f"{name:<12} requires: {reqs}")
        return 0
    if args.command == "run":
        selected = list(LOADERS) if args.all else args.names
        unknown = [n for n in selected if n not in LOADERS]
        if unknown:
            parser.error(
                f"unknown loader(s): {', '.join(unknown)}; choose from {', '.join(LOADERS)}"
            )
        try:
            ctx = build_ctx()
        except (PermissionError, ValueError, FileNotFoundError) as e:
            print(f"{e}")
        for name in selected:
            try:
                LOADERS[name].load(ctx)
            except Exception as e:
                print(f"Error running loader '{name}': {e}")
                return 1
        return 0
    return 0
