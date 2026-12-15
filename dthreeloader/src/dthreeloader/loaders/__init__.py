"""Loaders, one module per data source.

Every loader module provides:

    NAME: str                   # used on the command line: `dthreeloader run breeds`
    REQUIRES: tuple[str, ...]   # loaders that must run first
    def load(ctx) -> None: ...  # does the work; no side effects at import

LOADERS is the run order for `dthreeloader run --all`.
"""

from . import load_breeds, load_sires

LOADERS = {
    m.NAME: m
    for m in (
        load_breeds,
        load_sires,
    )
}
