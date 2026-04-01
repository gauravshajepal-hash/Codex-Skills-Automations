---
name: autoresearch-playbook
description: "Choose and apply the right autoresearch variant for the current codebase: code optimization, ML experimentation, literature extraction, evidence-to-model work, benchmark hardening, or research planning. Use when a user asks for autoresearch, self-improving loops, keep-or-revert optimization, or domain-specific adaptation of those patterns."
---

# AutoResearch Playbook

Use this skill when the user wants an autoresearch-style loop, or when the work clearly benefits from one:

- repeated optimize-evaluate-keep-or-revert cycles
- self-improving coding or ML experiments
- literature mining that must feed into a project or model
- adaptation of Karpathy-style autoresearch to a non-GPT domain

This skill is based on the two curated `awesome-autoresearch` repositories and turns them into a Codex-native workflow. It does not execute those repos directly.

## Workflow

1. Inspect the current repo with `scripts/detect_autoresearch_variant.py`.
2. Read only the relevant section in `references/variants.md`.
3. If the task is open-ended, failure-analysis-heavy, or literature-backed, prefer `same-model-council` first so the problem is decomposed before execution.
4. Default to `evidence-to-model-loop` unless the project already has a stable benchmark, trusted holdout, or clear evaluation artifact that justifies a narrower loop.
5. Use `deep-researcher` only as optional offline or batched support for supplemental literature collection, not as the default reasoning path.
6. If the work needs stronger technical rigor or experimental hygiene, combine it with `research-engineer`.
7. Define one narrow optimization unit, one evaluation harness, and one keep-or-revert rule before making edits.

## Detection

Preferred command:

```powershell
python "C:\Users\gaura\.codex\skills\autoresearch-playbook\scripts\detect_autoresearch_variant.py" .
```

If you need structured output:

```powershell
python "C:\Users\gaura\.codex\skills\autoresearch-playbook\scripts\detect_autoresearch_variant.py" . --json
```

## Variants

Read `references/variants.md` and choose the one that matches the repo and objective:

- `code-optimization-loop`
- `benchmark-hardening-loop`
- `ml-experiment-loop`
- `literature-extraction-loop`
- `evidence-to-model-loop`
- `research-planning-loop`

## Important Rule

Do not force a metric-optimization loop onto a problem that does not yet have a stable measurable target.

If the upstream council output is uncertain, contradictory, or evidence-thin, stay in `evidence-to-model-loop` until the evidence table, failure hypotheses, and evaluation gate are stable enough to support narrower optimization.

For sparse-data scientific work, especially literature-mined factor models, prefer `evidence-to-model-loop` first. That means:

- define the extraction schema,
- improve factor coverage and evidence quality,
- harden validation design,
- and only then optimize the predictive model.

Read `references/sparse-data-science.md` when the user is working from literature with weak or sparse data.

## Deliverable

The output of this skill should usually be:

- the selected autoresearch variant,
- why it fits the current codebase,
- the upstream council findings that matter most,
- the direct vs contextual evidence split if one exists,
- the target artifact to mutate,
- the evaluation metric or review gate,
- the keep-or-revert rule,
- the next 3 to 5 iterations to try.

If the user wants files scaffolded, create only the minimum needed, typically `GOAL.md`, `AUTORESEARCH.md`, or an evaluation harness.
