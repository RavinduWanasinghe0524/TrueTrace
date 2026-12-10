"""Evaluate labeled images: python -m tools.evaluate path/to/manifest.csv"""
import argparse
import asyncio
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter

from core.analyzer import WEIGHTS, analyze_image, determine_diagnosis
from detectors.ai_origin import AiOriginModel, apply_ai_origin_signal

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
        if (row.get("purpose") or "general") not in {"general", "product", "damage", "receipt"}:
            raise ValueError(f"Invalid investigation purpose: {row}")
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


async def evaluate(
    path: Path, split: str = "eval", ablate: bool = False, model_path: Path | None = None,
) -> dict:
    rows = load_manifest(path)
    selected = [row for row in rows if row["split"] == split]
    if not selected:
        raise ValueError(f"Manifest needs at least one {split} row")
    variants = {detector: [] for detector in WEIGHTS} if ablate else {}
    model = AiOriginModel(model_path) if model_path else None
    with_model = []
    for row in selected:
        image_bytes = Path(row["path"]).read_bytes()
        result, _ = await analyze_image(
            image_bytes, enable_ai_origin=False, check_document=row.get("purpose") == "receipt",
        )
        row["predicted"] = result.category
        row["verdict"] = result.verdict
        if model:
            candidate = apply_ai_origin_signal(result, model.score(image_bytes))
            with_model.append({**row, "predicted": candidate.category, "verdict": candidate.verdict})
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
    if not ablate and not model:
        return baseline
    report = {"baseline": baseline}
    if ablate:
        report["without_signal"] = {name: metrics(cases) for name, cases in variants.items()}
    if model:
        report["with_ai_origin_model"] = metrics(with_model)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--split", choices=("tune", "eval"), default="eval")
    parser.add_argument("--ablate", action="store_true", help="Compare baseline with each detector signal neutralized")
    parser.add_argument("--ai-origin-model", type=Path, help="Compare a pinned ONNX AI-origin model with the baseline")
    args = parser.parse_args()
    print(json.dumps(asyncio.run(evaluate(args.manifest, args.split, args.ablate, args.ai_origin_model)), indent=2))
