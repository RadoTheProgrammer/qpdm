import json
from platformdirs import user_data_path

DATA_DIR = user_data_path(
    "qpdm",
    "RadoTheProgrammer",
    ensure_exists=True
)

print(DATA_DIR)
SAVE_FILE = DATA_DIR / "progress.json"


def save_progress(progress):
    SAVE_FILE.write_text(
        json.dumps(progress, indent=2),
        encoding="utf-8"
    )


def load_progress():
    if not SAVE_FILE.exists():
        return {
            "known_flags": [],
            "best_score": 0,
            "games_played": 0
        }

    return json.loads(SAVE_FILE.read_text(encoding="utf-8"))