"""Evaluate labeled images: python -m tools.evaluate path/to/manifest.csv"""
import argparse
import asyncio
import csv
import hashlib
import json
from pathlib import Path

from core.analyzer import analyze_image

LABELS = {"authentic", "manipulated_image", "document_tampered", "ai_generated"}


def load_manifest(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or not {"path", "label", "source", "split"} <= rows[0].keys():
        raise ValueError("Manifest needs path,label,source,split and at least one row")
    hashes: dict[str, str] = {}
    for row in rows:
        if row["label"] not in LABELS or row["split"] not in {"tune", "eval"} or not row["source"].strip():
            raise ValueError(f"Invalid label, split, or source: {row}")
        image = (path.parent / row["path"]).resolve()
        data = image.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest in hashes and hashes[digest] != row["split"]:
            raise ValueError(f"Same image appears in tune and eval: {image}")
        hashes[digest] = row["split"]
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
            "false_positive_rate_on_authentic": round(sum(r["predicted"] not in {"authentic", "inconclusive"} for r in authentic) / len(authentic), 3) if authentic else None,
            "by_label": by_label,
        }
    return report


async def evaluate(path: Path) -> dict:
    rows = load_manifest(path)
    selected = [row for row in rows if row["split"] == "eval"]
    if not selected:
        raise ValueError("Manifest needs at least one untouched eval row")
    for row in selected:
        result, _ = await analyze_image(Path(row["path"]).read_bytes())
        row["predicted"] = result.category
    return metrics(selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(asyncio.run(evaluate(args.manifest)), indent=2))
