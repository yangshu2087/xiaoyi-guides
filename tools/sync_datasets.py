"""Build both global distribution packages from the public data snapshots."""

import csv
import json
from pathlib import Path
from shutil import copyfile


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def sync():
    channel = json.loads((DATA / "exchanges-fees-2026.json").read_text(encoding="utf-8"))
    for row in channel["exchanges"]:
        row["signupUrl"] = row["signupUrlGlobal"]
    tiers = json.loads((DATA / "binance-fee-tiers-2026.json").read_text(encoding="utf-8"))
    del tiers["officialSignupUrlChina"]

    for target in (ROOT / "datasets/kaggle", ROOT / "datasets/huggingface"):
        for name in ("research-fee-schedules-2026.csv", "research-fee-schedules-2026.json",
                     "binance-fee-tiers-2026.csv"):
            copyfile(DATA / name, target / name)
        for name, snapshot in (("exchanges-fees-2026.json", channel), ("binance-fee-tiers-2026.json", tiers)):
            (target / name).write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        with (target / "exchanges-fees-2026.csv").open("w", encoding="utf-8", newline="") as handle:
            rows = channel["exchanges"]
            csv.writer(handle, lineterminator="\n").writerow(rows[0])
            writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
            for row in rows:
                writer.writerow(v if isinstance(v, str) else json.dumps(v) for v in row.values())


if __name__ == "__main__":
    sync()
