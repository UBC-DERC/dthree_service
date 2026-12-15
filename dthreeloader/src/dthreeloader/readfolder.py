import pathlib


def readfolder(folder: str | pathlib.Path, glob: str) -> list[pathlib.Path]:
    if isinstance(folder, str):
        folder = pathlib.Path(folder)
    if not folder.is_dir():
        raise FileNotFoundError(folder)
    return sorted(folder.rglob(pattern=glob))
