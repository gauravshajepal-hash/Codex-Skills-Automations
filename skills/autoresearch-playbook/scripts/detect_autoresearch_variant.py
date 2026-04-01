from __future__ import annotations

import argparse
import json
import os
from collections import Counter, defaultdict
from pathlib import Path


MAX_FILES = 250
MAX_BYTES_PER_FILE = 12000
DOC_FILENAMES = {
    "readme.md",
    "license",
    "license.md",
    "changelog.md",
    "quickstart.md",
    "claude.md",
    "gemini.md",
    "contributing.md",
}


CONTENT_KEYWORDS = {
    "ml": [
        "sklearn",
        "xgboost",
        "lightgbm",
        "pytorch",
        "tensorflow",
        "keras",
        "catboost",
        "statsmodels",
        "pymc",
        "stan",
        "auc",
        "accuracy",
        "precision",
        "recall",
        "f1",
        "cross_val_score",
    ],
    "literature": [
        "pubmed",
        "pmid",
        "doi",
        "arxiv",
        "biorxiv",
        "medrxiv",
        "systematic review",
        "literature review",
        "references",
        "bibliography",
        "citation",
        "journal",
        "abstract",
    ],
    "benchmark": [
        "benchmark",
        "latency",
        "throughput",
        "runtime",
        "ops/sec",
        "allocations",
        "lighthouse",
        "pytest-benchmark",
        "profile",
        "perf",
    ],
    "tests": [
        "pytest",
        "unittest",
        "assert",
        "golden",
        "snapshot",
        "regression",
        "holdout",
        "validation",
    ],
    "planning": [
        "proposal",
        "roadmap",
        "hypothesis",
        "research question",
        "problem statement",
        "next steps",
        "methodology",
    ],
    "evidence_model": [
        "risk factor",
        "odds ratio",
        "hazard ratio",
        "effect size",
        "feature extraction",
        "weak supervision",
        "missing data",
        "sparse data",
        "factor model",
        "bayesian",
        "hierarchical",
        "cohort",
    ],
}


FILE_HINTS = {
    "ml": {"train.py", "training.py", "fit.py", "predict.py", "model.py", "models.py"},
    "literature": {"papers.csv", "papers.json", "references.bib", "literature.md", "review.md"},
    "benchmark": {"benchmark.py", "bench.py", "perf.py", "lighthouse.config.js"},
    "tests": {"pytest.ini", "conftest.py"},
    "planning": {"proposal.md", "plan.md", "notes.md", "idea.md"},
}


def iter_candidate_files(root: Path) -> list[Path]:
    candidates: list[Path] = []
    ignored_dirs = {
        ".git",
        ".venv",
        "node_modules",
        "__pycache__",
        ".next",
        ".idea",
        ".vscode",
        "dist",
        "build",
        "target",
        ".pytest_cache",
    }
    ignored_exts = {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".pdf",
        ".zip",
        ".parquet",
        ".feather",
        ".pt",
        ".bin",
        ".dll",
        ".exe",
    }
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ignored_dirs]
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.suffix.lower() in ignored_exts:
                continue
            candidates.append(path)
            if len(candidates) >= MAX_FILES:
                return candidates
    return candidates


def collect_signals(root: Path) -> tuple[dict[str, int], list[str], Counter]:
    scores: defaultdict[str, int] = defaultdict(int)
    reasons: list[str] = []
    ext_counter: Counter = Counter()
    for path in iter_candidate_files(root):
        ext_counter[path.suffix.lower() or "<noext>"] += 1
        name = path.name.lower()
        relative = str(path.relative_to(root)).replace("\\", "/").lower()

        for group, names in FILE_HINTS.items():
            if name in names:
                scores[group] += 3
                reasons.append(f"file hint: {relative} -> {group}")

        if "test" in relative or relative.startswith("tests/"):
            scores["tests"] += 2
        if "benchmark" in relative or "perf" in relative:
            scores["benchmark"] += 2
        if "paper" in relative or "literature" in relative or "reference" in relative:
            scores["literature"] += 2
        if "notebook" in relative or path.suffix.lower() == ".ipynb":
            scores["ml"] += 1
            scores["planning"] += 1

        try:
            text = path.read_text(encoding="utf-8", errors="ignore")[:MAX_BYTES_PER_FILE].lower()
        except OSError:
            continue

        weight = 0.35 if path.name.lower() in DOC_FILENAMES else 1.0

        for group, keywords in CONTENT_KEYWORDS.items():
            matches = sum(1 for keyword in keywords if keyword in text)
            if matches:
                weighted_matches = max(1, int(round(matches * weight)))
                scores[group] += weighted_matches
                if matches >= 2:
                    reasons.append(f"content: {relative} -> {group} ({weighted_matches})")

    return dict(scores), reasons[:20], ext_counter


def choose_variant(scores: dict[str, int]) -> tuple[str, list[str]]:
    ml = scores.get("ml", 0)
    literature = scores.get("literature", 0)
    benchmark = scores.get("benchmark", 0)
    tests = scores.get("tests", 0)
    planning = scores.get("planning", 0)
    evidence_model = scores.get("evidence_model", 0)

    if literature >= 6 and (ml >= 5 or evidence_model >= 4):
        return (
            "evidence-to-model-loop",
            [
                "you have both literature-mining signals and modeling signals",
                "optimize the evidence table and validation design before chasing model score",
            ],
        )
    if ml >= 8:
        return (
            "ml-experiment-loop",
            [
                "the repo contains training and evaluation signals",
                "a fixed evaluation harness and holdout protocol should drive the loop",
            ],
        )
    if literature >= 8:
        return (
            "literature-extraction-loop",
            [
                "the repo looks literature-centric",
                "prioritize extraction quality, provenance, and synthesis over mutation speed",
            ],
        )
    if benchmark >= 6 and tests >= 3:
        return (
            "code-optimization-loop",
            [
                "there are clear performance and verification signals",
                "mutate one hotspot at a time against a reproducible benchmark",
            ],
        )
    if tests >= 6:
        return (
            "benchmark-hardening-loop",
            [
                "the repo is test-heavy but lacks strong research/modeling signals",
                "optimize quality, reliability, and guardrails before performance",
            ],
        )
    if planning >= 4 or max(ml, literature, benchmark, tests) < 5:
        return (
            "research-planning-loop",
            [
                "the repo does not yet expose a stable optimization target",
                "start by defining the goal, metric, mutation unit, and review gate",
            ],
        )
    return (
        "research-planning-loop",
        [
            "signals are mixed or weak",
            "start with an explicit plan instead of guessing at an optimization loop",
        ],
    )


def suggested_metrics(variant: str) -> list[str]:
    mapping = {
        "code-optimization-loop": [
            "runtime, latency, throughput, memory, or build time",
            "paired with regression tests or golden checks",
        ],
        "benchmark-hardening-loop": [
            "test pass rate, flaky-test reduction, coverage on targeted paths",
            "plus a keep-or-revert gate using stable eval cases",
        ],
        "ml-experiment-loop": [
            "holdout AUC/F1/RMSE or task-specific score",
            "plus leakage checks and reward-hacking defenses",
        ],
        "literature-extraction-loop": [
            "evidence coverage, extraction precision, duplicate rate, provenance completeness",
            "plus synthesis quality on a fixed review rubric",
        ],
        "evidence-to-model-loop": [
            "factor coverage, evidence-table completeness, extraction reproducibility, external-validation readiness",
            "only then predictive score or calibration on the downstream model",
        ],
        "research-planning-loop": [
            "clarity of goal, mutation unit, evaluation package, and stop conditions",
        ],
    }
    return mapping[variant]


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect which autoresearch variant best fits the current repo.")
    parser.add_argument("path", nargs="?", default=".", help="Repo or project path")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    scores, reasons, ext_counter = collect_signals(root)
    variant, rationale = choose_variant(scores)
    result = {
        "path": str(root),
        "recommended_variant": variant,
        "rationale": rationale,
        "scores": scores,
        "suggested_metrics": suggested_metrics(variant),
        "filetype_sample": ext_counter.most_common(8),
        "signals": reasons,
    }

    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    print(f"Path: {result['path']}")
    print(f"Recommended variant: {result['recommended_variant']}")
    print("Why:")
    for item in result["rationale"]:
        print(f"- {item}")
    print("Suggested metrics:")
    for item in result["suggested_metrics"]:
        print(f"- {item}")
    print("Top signals:")
    for item in result["signals"][:10]:
        print(f"- {item}")
    print("Score summary:")
    for key in sorted(result["scores"]):
        print(f"- {key}: {result['scores'][key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
