"""dthreeloader: loads raw data sources into the D³ (DERC Dairy) database.

Each loader lives in `dthreeloader.loaders` and documents its own source,
target table, rules and rejects in its module docstring.

Run from the command line:

    dthreeloader list
    dthreeloader run breeds
    dthreeloader run --all --dry-run
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("dthreeloader")
except PackageNotFoundError:  # running from source without installing
    __version__ = "0+unknown"
