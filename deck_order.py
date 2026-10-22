import argparse
import csv
import math
import os
import random
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path


MODES = ("P2", "D2", "C2")
NEW_STATUS = "0"


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]], str, str]:
    content = path.read_bytes()
    encoding = "utf-8-sig" if content.startswith(b"\xef\xbb\xbf") else "utf-8"
    line_ending = "\r\n" if b"\r\n" in content else "\n"

    with path.open("r", encoding=encoding, newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = reader.fieldnames
        if not fieldnames or fieldnames[0] is None:
            raise ValueError(f"{path} must have a card ID column.")
        rows = list(reader)

    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError(f"{path} contains malformed CSV rows.")
    return list(fieldnames), rows, encoding, line_ending


def reorder_history(
    history_path: Path,
    stats_path: Path,
    seed: int | None = None,
    dry_run: bool = False,
) -> tuple[list[str], Path | None]:
    history_fields, history_rows, encoding, line_ending = read_csv(history_path)
    id_field = history_fields[0]
    if "Status" not in history_fields:
        raise ValueError(f"{history_path} has no 'Status' column.")

    stats_fields, stats_rows, _, _ = read_csv(stats_path)
    if not {"Pays", "Autres"}.issubset(stats_fields):
        raise ValueError(f"{stats_path} must contain 'Pays' and 'Autres' columns.")

    familiarity: dict[str, float] = {}
    for row in stats_rows:
        country = row["Pays"]
        if country in familiarity:
            raise ValueError(f"{stats_path} contains duplicate country {country!r}.")
        try:
            score = float(row["Autres"])
        except ValueError as error:
            raise ValueError(f"Invalid Autres score for {country!r}: {row['Autres']!r}.") from error
        if not math.isfinite(score) or score < 0:
            raise ValueError(f"Autres score for {country!r} must be a finite non-negative number.")
        familiarity[country] = score

    latest_status: dict[str, str] = {}
    for row in history_rows:
        latest_status[row[id_field]] = row["Status"].strip()

    candidate_countries = [
        card_id[:-3]
        for card_id, status in latest_status.items()
        if status == NEW_STATUS and card_id.endswith("_P2")
    ]
    missing_countries = [country for country in candidate_countries if country not in familiarity]
    if missing_countries:
        raise ValueError(f"Countries missing from {stats_path}: {', '.join(missing_countries)}")
    if not candidate_countries:
        raise ValueError("No currently-new P2 cards were found in the history.")

    rng = random.Random(seed)
    random_keys: dict[str, float] = {}
    for country in candidate_countries:
        score = familiarity[country]
        rate = score**3
        random_keys[country] = (
            -math.log(max(rng.random(), sys.float_info.min)) / rate
            if rate > 0
            else math.inf
        )
    ordered_countries = sorted(candidate_countries, key=random_keys.__getitem__)

    active_new_ids = {
        card_id for card_id, status in latest_status.items() if status == NEW_STATUS
    }
    ordered_card_ids = [
        f"{country}_{mode}"
        for country in ordered_countries
        for mode in MODES
        if f"{country}_{mode}" in active_new_ids
    ]
    target_ids = set(ordered_card_ids)
    rows_by_id: dict[str, dict[str, str]] = {}
    positions: list[int] = []
    for position, row in enumerate(history_rows):
        card_id = row[id_field]
        if card_id in target_ids:
            if card_id in rows_by_id:
                raise ValueError(f"New card {card_id!r} has more than one history row.")
            rows_by_id[card_id] = row
            positions.append(position)

    if set(rows_by_id) != target_ids:
        raise ValueError("Could not find exactly one history row for every new card to reorder.")

    current_order = [history_rows[position][id_field] for position in positions]
    if current_order == ordered_card_ids or dry_run:
        return ordered_countries, None

    for position, card_id in zip(positions, ordered_card_ids):
        history_rows[position] = rows_by_id[card_id]

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_path = history_path.with_name(f"{history_path.stem}.{timestamp}.csv.bak")
    temporary_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding=encoding,
            newline="",
            dir=history_path.parent,
            delete=False,
        ) as csv_file:
            temporary_path = csv_file.name
            writer = csv.DictWriter(
                csv_file,
                fieldnames=history_fields,
                lineterminator=line_ending,
            )
            writer.writeheader()
            writer.writerows(history_rows)

        shutil.copy2(history_path, backup_path)
        os.replace(temporary_path, history_path)
    finally:
        if temporary_path is not None and os.path.exists(temporary_path):
            os.unlink(temporary_path)

    return ordered_countries, backup_path


def main() -> int:
    project_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Reorder new P2, D2, and C2 cards in data/history.csv."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=project_dir / "data",
        help="directory containing history.csv (default: ./data)",
    )
    parser.add_argument(
        "--stats",
        type=Path,
        default=project_dir / "stats.csv",
        help="country familiarity CSV (default: ./stats.csv)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="make the weighted random order reproducible",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show the planned order without changing history.csv",
    )
    args = parser.parse_args()

    try:
        countries, backup_path = reorder_history(
            args.data_dir / "history.csv",
            args.stats,
            seed=args.seed,
            dry_run=args.dry_run,
        )
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    action = "Would order" if args.dry_run else "Ordered"
    print(f"{action} new P2/D2/C2 cards for {len(countries)} countries.")
    if countries:
        print("First countries:", ", ".join(countries[:10]))
    if backup_path is not None:
        print(f"Original history backed up to: {backup_path}")
    elif not args.dry_run:
        print("History was already in that order; no file was changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())