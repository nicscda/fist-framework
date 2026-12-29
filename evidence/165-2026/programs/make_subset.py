#!/usr/bin/env python3
"""Draw a stratified subset of case ids. Input CSV has no summaries."""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

CAP = 300
SEED = 20261229


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", required=True, help="CSV with id,case_type")
    parser.add_argument("--keep", help="optional file of case ids to keep first")
    parser.add_argument("--out", required=True, help="output file, one id per line")
    parser.add_argument("--sampling", help="optional JSON sampling summary")
    args = parser.parse_args()

    by_type: dict[str, list[str]] = defaultdict(list)
    with Path(args.cases).open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            by_type[row["case_type"]].append(row["id"])

    keep = set()
    if args.keep:
        keep = {
            line.strip()
            for line in Path(args.keep).read_text(encoding="utf-8").splitlines()
            if line.strip()
        }

    rng = random.Random(SEED)
    picked: dict[str, list[str]] = {}
    for case_type in sorted(by_type):
        ids = sorted(by_type[case_type])
        if len(ids) <= CAP:
            chosen = ids[:]
            rng.shuffle(chosen)
        else:
            kept = [case_id for case_id in ids if case_id in keep]
            rest = [case_id for case_id in ids if case_id not in keep]
            chosen = kept + rng.sample(rest, CAP - len(kept))
            rng.shuffle(chosen)
        picked[case_type] = chosen

    order: list[str] = []
    for index in range(CAP):
        for case_type in sorted(picked):
            if index < len(picked[case_type]):
                order.append(picked[case_type][index])

    Path(args.out).write_text("\n".join(order) + "\n", encoding="utf-8")
    if args.sampling:
        summary = {
            case_type: {
                "total": len(by_type[case_type]),
                "sampled": len(picked[case_type]),
            }
            for case_type in sorted(by_type)
        }
        Path(args.sampling).write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(len(order))


if __name__ == "__main__":
    main()
