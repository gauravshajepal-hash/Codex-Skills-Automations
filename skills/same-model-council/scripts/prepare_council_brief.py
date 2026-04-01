from __future__ import annotations

import argparse
import json
import os
import subprocess
from collections import Counter
from pathlib import Path


MAX_ROOT_FILES = 40
MAX_SCAN_FILES = 250


def _general_research_roles(
    evidence_focus: str,
    evidence_deliverable: str,
    validity_focus: str,
    validity_deliverable: str,
    modeling_focus: str,
    modeling_deliverable: str,
    evaluation_focus: str,
    evaluation_deliverable: str,
) -> list[dict[str, str]]:
    return [
        {
            "role": "Evidence Agent",
            "focus": evidence_focus,
            "deliverable": evidence_deliverable,
        },
        {
            "role": "Validity Skeptic",
            "focus": validity_focus,
            "deliverable": validity_deliverable,
        },
        {
            "role": "Representation / Modeling Agent",
            "focus": modeling_focus,
            "deliverable": modeling_deliverable,
        },
        {
            "role": "Evaluation / Failure Agent",
            "focus": evaluation_focus,
            "deliverable": evaluation_deliverable,
        },
    ]


ROLE_PACKS = {
    "evidence-to-model-loop": _general_research_roles(
        evidence_focus="direct evidence, contextual evidence, provenance quality, and factor or claim normalization",
        evidence_deliverable="a citation-grounded evidence map with direct-vs-contextual labels",
        validity_focus="confounding, endpoint mismatch, construct mismatch, missingness, and transportability",
        validity_deliverable="the strongest validity threats and what evidence is too weak to trust",
        modeling_focus="what can actually be encoded from the available evidence, plus justified model or artifact choices",
        modeling_deliverable="a representation plan that avoids overfitting sparse or weak evidence",
        evaluation_focus="why the current approach is failing, which checks must happen first, and what would count as a false win",
        evaluation_deliverable="first audits and bounded experiments with trusted evaluation gates",
    ),
    "ml-experiment-loop": _general_research_roles(
        evidence_focus="baselines, ablations, comparable systems, and the strongest direct evidence from the repo or literature",
        evidence_deliverable="a ranked evidence table for plausible improvement directions",
        validity_focus="leakage, data contamination, invalid proxies, and unjustified causal interpretations",
        validity_deliverable="the highest-risk assumptions and no-go interpretations",
        modeling_focus="what representation, feature, and model complexity are actually justified",
        modeling_deliverable="a constrained modeling plan with simpler alternatives first",
        evaluation_focus="holdout design, benchmark stability, error clusters, and why current wins may be fake",
        evaluation_deliverable="first ablations and validation checks before model churn",
    ),
    "literature-extraction-loop": _general_research_roles(
        evidence_focus="retrieval coverage, provenance completeness, direct-vs-contextual evidence, and source-family gaps",
        evidence_deliverable="a source map plus the strongest candidate extraction targets",
        validity_focus="schema ambiguity, deduplication mistakes, conflict handling, and evidence over-counting",
        validity_deliverable="the main threats to extraction precision and evidence integrity",
        modeling_focus="the canonical schema or representation that should exist before downstream modeling",
        modeling_deliverable="a normalized extraction target with required fields and edge cases",
        evaluation_focus="audit sampling, extraction precision, coverage measurement, and where the current pipeline fails",
        evaluation_deliverable="the next review package and first pipeline mutations",
    ),
    "code-optimization-loop": [
        {
            "role": "Profiler",
            "focus": "hotspots, bottlenecks, and high-yield optimization targets",
            "deliverable": "top hotspots and likely gains",
        },
        {
            "role": "Correctness Skeptic",
            "focus": "what optimizations are unsafe or likely to regress behavior",
            "deliverable": "optimization risks and guardrails",
        },
        {
            "role": "Benchmark Auditor",
            "focus": "benchmark realism and measurement stability",
            "deliverable": "how to avoid benchmark noise and false wins",
        },
        {
            "role": "Mutation Planner",
            "focus": "small bounded changes against the benchmark",
            "deliverable": "experiment batch with keep-or-revert rules",
        },
    ],
    "benchmark-hardening-loop": [
        {
            "role": "Eval Architect",
            "focus": "quality gates, golden sets, and failure taxonomies",
            "deliverable": "a stable evaluation package",
        },
        {
            "role": "Regression Hunter",
            "focus": "silent failure modes and missing cases",
            "deliverable": "high-risk untested behaviors",
        },
        {
            "role": "Quality Planner",
            "focus": "changes that improve behavior without metric gaming",
            "deliverable": "next interventions with validation rules",
        },
    ],
    "research-planning-loop": _general_research_roles(
        evidence_focus="the strongest existing support for the idea, comparable projects, and missing prerequisites",
        evidence_deliverable="an evidence map for what is already known vs still assumed",
        validity_focus="hidden blockers, invalid assumptions, and reasons the project framing may be wrong",
        validity_deliverable="the assumptions that must be tested before iteration starts",
        modeling_focus="the right first artifact, representation, or system boundary to build",
        modeling_deliverable="a concrete first-build plan instead of an overbroad roadmap",
        evaluation_focus="what measurable gate, review package, or stop condition is required before autoresearch begins",
        evaluation_deliverable="an initial evaluation harness and failure-first plan",
    ),
}


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _root_listing(root: Path) -> list[str]:
    items = []
    for child in sorted(root.iterdir(), key=lambda p: p.name.lower())[:MAX_ROOT_FILES]:
        suffix = "/" if child.is_dir() else ""
        items.append(f"{child.name}{suffix}")
    return items


def _filetype_counts(root: Path) -> list[tuple[str, int]]:
    counter: Counter[str] = Counter()
    scanned = 0
    ignored_dirs = {".git", ".venv", "node_modules", "__pycache__", ".next", "dist", "build", "target"}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ignored_dirs]
        for filename in filenames:
            ext = Path(filename).suffix.lower() or "<noext>"
            counter[ext] += 1
            scanned += 1
            if scanned >= MAX_SCAN_FILES:
                return counter.most_common(12)
    return counter.most_common(12)


def _git_status(root: Path) -> dict[str, int] | None:
    git_dir = root / ".git"
    if not git_dir.exists():
        return None
    result = subprocess.run(
        ["git", "-C", str(root), "status", "--short"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    summary = {"changed": 0, "untracked": 0}
    for line in lines:
        if line.startswith("??"):
            summary["untracked"] += 1
        else:
            summary["changed"] += 1
    return summary


def _detect_variant(root: Path) -> dict | None:
    detector = Path(r"C:\Users\gaura\.codex\skills\autoresearch-playbook\scripts\detect_autoresearch_variant.py")
    if not detector.exists():
        return None
    result = subprocess.run(
        ["python", str(detector), str(root), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return None


def _recommended_search_mode(variant: str) -> str:
    if variant in {"evidence-to-model-loop", "literature-extraction-loop", "research-planning-loop"}:
        return "bounded-agent-led evidence gathering"
    if variant == "ml-experiment-loop":
        return "bounded-agent-led benchmarks and comparable examples"
    return "repo-first"


def _default_downstream_variant(detected_variant: str) -> str:
    if detected_variant in {
        "evidence-to-model-loop",
        "ml-experiment-loop",
        "literature-extraction-loop",
        "research-planning-loop",
    }:
        return "evidence-to-model-loop"
    return detected_variant


def _variant_metrics(variant: str) -> list[str]:
    mapping = {
        "code-optimization-loop": [
            "runtime, latency, throughput, memory, or build time",
            "paired with regression tests or golden checks",
        ],
        "benchmark-hardening-loop": [
            "test pass rate, flaky-test reduction, and targeted quality metrics",
            "plus stable holdout cases to prevent regressions",
        ],
        "ml-experiment-loop": [
            "holdout AUC, F1, RMSE, calibration, or task-specific score",
            "plus leakage checks and significance discipline",
        ],
        "literature-extraction-loop": [
            "coverage, extraction precision, duplicate rate, and provenance completeness",
            "plus a manual audit sample for schema quality",
        ],
        "evidence-to-model-loop": [
            "factor coverage, evidence-table completeness, extraction reproducibility, and external-validation readiness",
            "only then predictive score or calibration on the downstream model",
        ],
        "research-planning-loop": [
            "clarity of objective, mutation unit, evaluation harness, and stop condition",
        ],
    }
    return mapping[variant]


def _apply_question_override(
    question: str,
    root_listing: list[str],
    filetype_sample: list[tuple[str, int]],
    current_variant: str,
) -> str:
    q = question.lower()
    root_text = " ".join(root_listing).lower()
    ext_map = dict(filetype_sample)

    evidence_terms = {
        "hiv",
        "factor",
        "factors",
        "literature",
        "pubmed",
        "biorxiv",
        "medrxiv",
        "sparse",
        "cohort",
        "effect size",
        "hazard ratio",
        "odds ratio",
        "risk model",
        "evidence table",
    }
    ml_terms = {
        "model not performing",
        "underperform",
        "auc",
        "f1",
        "rmse",
        "calibration",
        "overfit",
        "baseline",
        "validation",
        "predictive",
    }
    skill_terms = {
        "make it into a skill",
        "adapt this repo",
        "codex skill",
        "same-model",
        "same model",
        "spawn multiple agents",
        "council skill",
    }
    literature_terms = {
        "extract",
        "schema",
        "dedupe",
        "citation",
        "systematic review",
        "literature review",
    }
    perf_terms = {"latency", "throughput", "runtime", "slow", "performance", "benchmark"}

    if any(term in q for term in skill_terms):
        return "research-planning-loop"
    if any(term in q for term in evidence_terms):
        return "evidence-to-model-loop"
    if any(term in q for term in literature_terms):
        return "literature-extraction-loop"
    if any(term in q for term in perf_terms):
        return "code-optimization-loop"
    if any(term in q for term in ml_terms):
        return "ml-experiment-loop"

    if "frontend/" in root_text and "backend/" in root_text and ext_map.get(".jsx", 0) >= 5:
        if current_variant == "evidence-to-model-loop":
            return "research-planning-loop"

    return current_variant


def build_brief(root: Path, question: str) -> dict:
    variant_info = _detect_variant(root) or {}
    root_listing = _root_listing(root)
    filetype_sample = _filetype_counts(root)
    detected_variant = _apply_question_override(
        question,
        root_listing,
        filetype_sample,
        variant_info.get("recommended_variant", "research-planning-loop"),
    )
    variant = _default_downstream_variant(detected_variant)
    rationale = list(variant_info.get("rationale", []))
    if variant != detected_variant:
        rationale.append(
            f"defaulting downstream council handoff to {variant} until the evaluation artifact is stable enough for {detected_variant}"
        )
    return {
        "repo_path": str(root),
        "question": question,
        "detected_variant": detected_variant,
        "recommended_variant": variant,
        "variant_rationale": rationale,
        "suggested_metrics": _variant_metrics(variant),
        "root_listing": root_listing,
        "filetype_sample": filetype_sample,
        "git_status": _git_status(root),
        "search_mode": _recommended_search_mode(variant),
        "recommended_council_size": len(ROLE_PACKS[variant]),
        "roles": ROLE_PACKS[variant],
        "autoresearch_handoff": {
            "default_variant": variant,
            "objective": "one measurable improvement target",
            "evaluation_harness": "a stable benchmark, holdout, or review package",
            "mutation_units": "one bounded change per iteration",
            "stop_rule": "keep only if the trusted evaluation improves",
        },
    }


def render_markdown(brief: dict) -> str:
    lines: list[str] = []
    lines.append(f"Repo: {brief['repo_path']}")
    lines.append(f"Question: {brief['question']}")
    if brief["detected_variant"] != brief["recommended_variant"]:
        lines.append(f"Detected variant: {brief['detected_variant']}")
    lines.append(f"Recommended variant: {brief['recommended_variant']}")
    if brief["variant_rationale"]:
        lines.append("Why:")
        for item in brief["variant_rationale"]:
            lines.append(f"- {item}")
    if brief["suggested_metrics"]:
        lines.append("Suggested metrics:")
        for item in brief["suggested_metrics"]:
            lines.append(f"- {item}")
    lines.append(f"Search mode: {brief['search_mode']}")
    if brief["git_status"]:
        lines.append(
            f"Git status: {brief['git_status']['changed']} changed, {brief['git_status']['untracked']} untracked"
        )
    lines.append("Root sample:")
    for item in brief["root_listing"]:
        lines.append(f"- {item}")
    lines.append("File types:")
    for ext, count in brief["filetype_sample"]:
        lines.append(f"- {ext}: {count}")
    lines.append("Council roles:")
    for role in brief["roles"]:
        lines.append(f"- {role['role']}: focus on {role['focus']}; deliver {role['deliverable']}")
    lines.append("AutoResearch handoff:")
    lines.append(f"- Default variant: {brief['autoresearch_handoff']['default_variant']}")
    lines.append(f"- Objective: {brief['autoresearch_handoff']['objective']}")
    lines.append(f"- Evaluation harness: {brief['autoresearch_handoff']['evaluation_harness']}")
    lines.append(f"- Mutation units: {brief['autoresearch_handoff']['mutation_units']}")
    lines.append(f"- Stop rule: {brief['autoresearch_handoff']['stop_rule']}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare a same-model council brief for the current repo and question.")
    parser.add_argument("path", nargs="?", default=".", help="Repo or project path")
    parser.add_argument("--question", required=True, help="Question for the council")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of markdown")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    brief = build_brief(root, args.question)
    if args.json:
        print(json.dumps(brief, indent=2))
    else:
        print(render_markdown(brief))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
