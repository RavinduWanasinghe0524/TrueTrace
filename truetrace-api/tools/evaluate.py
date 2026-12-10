"""Evaluate labeled images: python -m tools.evaluate path/to/manifest.csv"""
import argparse
import asyncio
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter

from core.analyzer import WEIGHTS, analyze_image, determine_diagnosis

LABELS = {"authentic", "manipulated_image", "document_tampered", "ai_generated"}


def load_manifest(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or not {"path", "label", "source", "split"} <= rows[0].keys():
        raise ValueError("Manifest needs path,label,source,split and at least one row")
    hashes: dict[str, str] = {}
    groups: dict[str, str] = {}
    for row in rows:
        if row["label"] not in LABELS or row["split"] not in {"tune", "eval"} or not row["source"].strip():
            raise ValueError(f"Invalid label, split, or source: {row}")
        image = (path.parent / row["path"]).resolve()
        data = image.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest in hashes and hashes[digest] != row["split"]:
            raise ValueError(f"Same image appears in tune and eval: {image}")
        hashes[digest] = row["split"]
        group = (row.get("group") or "").strip()
        if group and groups.setdefault(group, row["split"]) != row["split"]:
            raise ValueError(f"Related images appear in both splits: {group}")
        row["path"] = str(image)
    return rows


def metrics(rows: list[dict]) -> dict:
    report = {}
    for name, group in [("overall", rows), *[(source, [r for r in rows if r["source"] == source]) for source in sorted({r["source"] for r in rows})]]:
        counts = {label: {"tp": 0, "fp": 0, "fn": 0} for label in LABELS}
        for row in group:
            actual, predicted = row["label"], row["predicted"]
            for label in LABELS:
                counts[label]["tp"] += actual == label and predicted == label
                counts[label]["fp"] += actual != label and predicted == label
                counts[label]["fn"] += actual == label and predicted != label
        by_label = {}
        for label, c in sorted(counts.items()):
            by_label[label] = {
                "precision": round(c["tp"] / (c["tp"] + c["fp"]), 3) if c["tp"] + c["fp"] else None,
                "recall": round(c["tp"] / (c["tp"] + c["fn"]), 3) if c["tp"] + c["fn"] else None,
            }
        authentic = [r for r in group if r["label"] == "authentic"]
        report[name] = {
            "cases": len(group),
            "inconclusive": sum(r["predicted"] == "inconclusive" for r in group),
            "verdict_counts": dict(Counter(r.get("verdict", r["predicted"]) for r in group)),
            "false_positive_rate_on_authentic": round(sum(r["predicted"] not in {"authentic", "inconclusive"} for r in authentic) / len(authentic), 3) if authentic else None,
            "by_label": by_label,
        }
    return report


async def evaluate(path: Path, split: str = "eval", ablate: bool = False) -> dict:
    rows = load_manifest(path)
    selected = [row for row in rows if row["split"] == split]
    if not selected:
        raise ValueError(f"Manifest needs at least one {split} row")
    variants = {detector: [] for detector in WEIGHTS} if ablate else {}
    for row in selected:
        result, _ = await analyze_image(Path(row["path"]).read_bytes())
        row["predicted"] = result.category
        row["verdict"] = result.verdict
        for detector, cases in variants.items():
            # Preserve failures and compare score contributions with fixed weights and thresholds.
            signals = [
                item.model_copy(update={"score": 0, "result": "Pass", "details": ""})
                if item.detector == detector and "unavailable" not in item.details.lower() else item
                for item in result.results
            ]
            _, verdict, _, category, _, _ = determine_diagnosis(signals)
            cases.append({**row, "predicted": category, "verdict": verdict})
    baseline = metrics(selected)
    if not ablate:
        return baseline
    return {"baseline": baseline, "without_signal": {name: metrics(cases) for name, cases in variants.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--split", choices=("tune", "eval"), default="eval")
    parser.add_argument("--ablate", action="store_true", help="Compare baseline with each detector signal neutralized")
    args = parser.parse_args()
    print(json.dumps(asyncio.run(evaluate(args.manifest, args.split, args.ablate)), indent=2))
