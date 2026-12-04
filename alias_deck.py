import os
import subprocess
from pathlib import Path

from platformdirs import user_data_path

DATA_DIR = Path(user_data_path("qpdm", "RadoTheProgrammer", ensure_exists=True))
DECK_DIR = DATA_DIR / "deck"
SOURCE_DECK = Path(__file__).resolve().parent / "deck"

if not SOURCE_DECK.is_dir():
    raise FileNotFoundError(f"Deck directory not found: {SOURCE_DECK}")

if DECK_DIR.exists():
    if os.path.samefile(DECK_DIR, SOURCE_DECK):
        print(f"Deck alias already exists: {DECK_DIR}")
    else:
        raise FileExistsError(f"Deck path already exists and is not this alias: {DECK_DIR}")
elif os.name == "nt":
    subprocess.run(
        f'mklink /J "{DECK_DIR}" "{SOURCE_DECK}"',
        shell=True,
        check=True,
    )
else:
    os.symlink(SOURCE_DECK, DECK_DIR, target_is_directory=True)