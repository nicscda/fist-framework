#!/usr/bin/env python3
"""Rebuild public aggregates from labels and mapping tables.

Inputs in this directory contain no case-summary text.
Weights use each case type's population in the 53,544-case source
divided by that type's subset count.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
POPULATION = 53544
UNMAPPED_FAMILY = "無對應劇本"
FAMILY_NAMES = {
    "transaction_fraud": ("交易欺詐類", "Transaction fraud"),
    "benefit_inducement": ("利益誘導類", "Benefit inducement"),
    "emotional_manipulation": ("情感操控類", "Emotional manipulation"),
    "identity_manipulation": ("身分操控類", "Identity manipulation"),
    "account_compromise": ("帳戶侵害類", "Account compromise"),
    UNMAPPED_FAMILY: ("無對應劇本", "No matching script"),
}
NINE = [
    "CHARITY",
    "INVESTMENT",
    "JOBS_AND_EMPLOYMENT",
    "MONEY_MULES",
    "PRODUCT_AND_SERVICE",
    "ROMANCE",
    "UNEXPECTED_MONEY",
    "IMPERSONATION",
    "THREAT_AND_EXTORTION",
    "OTHER",
]


def read_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(name: str, fieldnames: list[str], rows: list[dict]) -> None:
    with (HERE / name).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def load_labels() -> list[dict]:
    rows = []
    with (HERE / "labels.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def load_yaml_dir(folder: Path) -> list[dict]:
    items = []
    for path in sorted(folder.glob("*.yaml")):
        items.append(yaml.safe_load(path.read_text(encoding="utf-8")))
    return items


def pct(part: float, whole: float) -> str:
    if not whole:
        return "0.00%"
    return f"{(part / whole) * 100:.2f}%"


def family_name(family_id: str) -> str:
    return family_id if family_id else UNMAPPED_FAMILY


def main() -> None:
    labels = load_labels()
    types = {row["id"]: row["case_type"] for row in read_csv("subset_types.csv")}
    type_nine = {
        row["case_type"]: row["primary"] for row in read_csv("b2_type_nine.csv")
    }
    mapping = read_csv("b1_type_script_family.csv")
    population = {row["case_type"]: int(row["population"]) for row in mapping}
    family_of = {row["case_type"]: family_name(row["family_id"]) for row in mapping}
    sample = Counter(types[row["id"]] for row in labels if row["id"] in types)
    weights = {
        case_type: population.get(case_type, sample[case_type]) / sample[case_type]
        for case_type in sample
    }

    technique_cases: Counter[str] = Counter()
    technique_weighted: dict[str, float] = defaultdict(float)
    lookup_cases: Counter[str] = Counter()
    model_cases: Counter[str] = Counter()
    lookup_weighted: dict[str, float] = defaultdict(float)
    model_weighted: dict[str, float] = defaultdict(float)
    family_cases: Counter[tuple[str, str]] = Counter()
    family_weighted: dict[tuple[str, str], float] = defaultdict(float)

    for row in labels:
        case_type = types.get(row["id"], "")
        weight = weights.get(case_type, 1.0)
        lookup_id = type_nine.get(case_type, "OTHER")
        model_id = row.get("category") or "OTHER"
        lookup_cases[lookup_id] += 1
        model_cases[model_id] += 1
        lookup_weighted[lookup_id] += weight
        model_weighted[model_id] += weight
        family_key = (family_of.get(case_type, UNMAPPED_FAMILY), lookup_id)
        family_cases[family_key] += 1
        family_weighted[family_key] += weight
        for technique_id in row.get("techniques") or []:
            technique_cases[technique_id] += 1
            technique_weighted[technique_id] += weight

    techniques = load_yaml_dir(ROOT / "data" / "techniques")
    technique_rows = []
    for item in techniques:
        technique_id = item["id"]
        technique_rows.append(
            {
                "id": technique_id,
                "name": item.get("name", technique_id),
                "cases": technique_cases.get(technique_id, 0),
                "weighted": round(technique_weighted.get(technique_id, 0.0), 1),
            }
        )
    technique_rows.sort(key=lambda item: item["id"])
    write_csv(
        "technique_counts.csv",
        ["id", "name", "cases", "weighted"],
        technique_rows,
    )

    dist_rows: list[dict[str, Any]] = []
    for category_id in NINE:
        dist_rows.append(
            {
                "id": category_id,
                "lookup_cases": lookup_cases[category_id],
                "lookup_weighted": round(lookup_weighted[category_id], 1),
                "lookup_share": round(lookup_weighted[category_id] / POPULATION, 4),
                "model_cases": model_cases[category_id],
                "model_weighted": round(model_weighted[category_id], 1),
                "model_share": round(model_weighted[category_id] / POPULATION, 4),
            }
        )
    write_csv(
        "category_distribution.csv",
        [
            "id",
            "lookup_cases",
            "lookup_weighted",
            "lookup_share",
            "model_cases",
            "model_weighted",
            "model_share",
        ],
        dist_rows,
    )
    write_csv(
        "family_category.csv",
        ["family", "category", "cases", "weighted"],
        [
            {
                "family": family,
                "category": category,
                "cases": count,
                "weighted": round(family_weighted[(family, category)], 1),
            }
            for (family, category), count in sorted(family_cases.items())
        ],
    )

    labels_by_type: dict[str, list[dict]] = defaultdict(list)
    for row in labels:
        labels_by_type[types.get(row["id"], "")].append(row)

    coverage_rows = []
    stage_rows = []
    site_scripts = {}
    for script in load_yaml_dir(ROOT / "data" / "scripts"):
        related = []
        for case_type in script.get("case_types") or []:
            related.extend(labels_by_type.get(case_type, []))
        cited = {
            technique_id
            for stage in script.get("stages") or []
            for technique_id in stage.get("techniques") or []
        }
        hit = sum(
            1 for row in related if cited.intersection(row.get("techniques") or [])
        )
        coverage_rows.append(
            {
                "id": script["id"],
                "name": script.get("name", script["id"]),
                "name_en": script.get("name_en", script.get("name", script["id"])),
                "subset_cases": len(related),
                "cases_with_any_cited_technique": hit,
                "coverage": round(hit / len(related), 4) if related else 0,
            }
        )
        stage_map: dict[str, dict[str, str | None]] = {}
        for stage in script.get("stages") or []:
            stage_map[stage["id"]] = {}
            for technique_id in stage.get("techniques") or []:
                appearances = sum(
                    1
                    for row in related
                    if technique_id in (row.get("techniques") or [])
                )
                rate = round(appearances / len(related), 4) if related else 0
                stage_rows.append(
                    {
                        "script_id": script["id"],
                        "stage_id": stage["id"],
                        "technique_id": technique_id,
                        "appearances": appearances,
                        "subset_cases": len(related),
                        "rate": rate,
                    }
                )
                stage_map[stage["id"]][technique_id] = (
                    f"{rate * 100:.1f}%" if related else None
                )
        site_scripts[script["id"]] = {
            "subset_cases": len(related),
            "stages": stage_map,
        }

    write_csv(
        "script_coverage.csv",
        [
            "id",
            "name",
            "name_en",
            "subset_cases",
            "cases_with_any_cited_technique",
            "coverage",
        ],
        coverage_rows,
    )
    write_csv(
        "script_stage_rates.csv",
        [
            "script_id",
            "stage_id",
            "technique_id",
            "appearances",
            "subset_cases",
            "rate",
        ],
        stage_rows,
    )

    site = {
        "methods_zh": (HERE / "METHODS.md").read_text(encoding="utf-8"),
        "methods_en": (HERE / "METHODS.en.md").read_text(encoding="utf-8"),
        "techniques": {
            row["id"]: {"cases": row["cases"], "weighted": row["weighted"]}
            for row in technique_rows
            if row["cases"]
        },
        "technique_rows": [row for row in technique_rows if row["cases"]],
        "scripts": site_scripts,
        "script_rows": [
            {
                "id": row["id"],
                "name": row["name"],
                "name_en": row.get("name_en") or row["name"],
                "coverage": f"{row['coverage'] * 100:.1f}%",
                "subset_cases": row["subset_cases"],
            }
            for row in coverage_rows
        ],
        "category_lookup": {
            str(row["id"]): pct(float(row["lookup_weighted"]), POPULATION)
            for row in dist_rows
        },
        "category_model": {
            str(row["id"]): pct(float(row["model_weighted"]), POPULATION)
            for row in dist_rows
        },
        "category_lookup_cases": {
            str(row["id"]): int(row["lookup_cases"]) for row in dist_rows
        },
        "category_model_cases": {
            str(row["id"]): int(row["model_cases"]) for row in dist_rows
        },
        "category_rows": [
            {
                "id": row["id"],
                "lookup_cases": row["lookup_cases"],
                "lookup_weighted": row["lookup_weighted"],
                "lookup": pct(float(row["lookup_weighted"]), POPULATION),
                "model_cases": row["model_cases"],
                "model_weighted": row["model_weighted"],
                "model": pct(float(row["model_weighted"]), POPULATION),
            }
            for row in dist_rows
        ],
        "family_rows": [
            {
                "family": family,
                "family_name": FAMILY_NAMES.get(family, (family, family))[0],
                "family_name_en": FAMILY_NAMES.get(family, (family, family))[1],
                "category": category,
                "cases": count,
                "weighted": round(family_weighted[(family, category)], 1),
            }
            for (family, category), count in sorted(family_cases.items())
        ],
    }
    (HERE / "site.json").write_text(
        json.dumps(site, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
