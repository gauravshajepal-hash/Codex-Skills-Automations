---
name: slop-killer
description: Apply an Airlock-style production gate inside Codex: inspect recent changes and current repo state, find production-readiness blockers, likely bugs, and measurable performance regressions using only concrete repo evidence, fix the highest-leverage issues, rerun validation, and automatically commit and push the validated result to GitHub when safe. Use when the user wants to productionize a repo, kill slop before push, harden code, run a pre-push gate, or auto-publish after cleanup.
---

# Slop Killer

Use this skill as the Windows-safe Codex equivalent of an Airlock-style local gate.

Important:

- Upstream Airlock is still macOS-only according to the current README.
- On this Windows machine, use this skill instead of claiming a real Airlock install.

## Contract

Read `references/production-gate-contract.md` first.
Then read `references/desloppify-backend.md`.

This skill wraps that contract and applies it directly inside the current repo.

## Workflow

1. Run `scripts/preflight_push.py` in the target repo.
2. Confirm the repo and remote state before changing anything.
3. Run `scripts/run_desloppify.py` to provision and use `desloppify` in an isolated tool environment.
4. Use `desloppify` as the default code-quality backend:
   - ensure `.desloppify/` is ignored
   - run `scan`
   - work the `next` queue
   - rescan when the queue has materially changed
5. Apply the production gate using:
   - `production-code-audit`
   - `systematic-debugging`
   - `testing-patterns`
   - `research-engineer`
6. Ground every finding in concrete repo evidence.
7. Fix only the highest-leverage issues that are supported by evidence.
8. Re-run the smallest relevant validation set that actually tests the changed surface.
9. Auto-commit and auto-push when the safety conditions below are met.

## Safety Conditions For Auto Push

Auto-push is required by this skill, but only when all of these are true:

- the repo is on a named branch, not detached HEAD
- `origin` exists
- the remote is GitHub-like
- there are no unrelated pre-existing changes that would be swept into the commit
- the relevant validations passed, or the user explicitly accepted a known failing state
- the resulting commit reflects only the work done for this gate

If any of those conditions fail, stop and report the exact blocker instead of pushing partial garbage.

## Push Rules

- Use non-interactive git commands only.
- Commit with an intentional message that states the gate result.
- Push the current branch to `origin`.
- If no code or config changes were needed, do not create an empty commit just to satisfy the skill.
- If authentication fails, report the exact remote/auth failure and stop.

## What Counts As Evidence

Use only concrete evidence such as:

- `git diff`
- failing tests
- CI config
- benchmark outputs
- traces
- timings
- flamegraphs
- lint/typecheck output
- directly inspected code paths

Do not invent failures, regressions, or production risks.

## Scope Control

- Prefer minimal safe fixes over refactors.
- If the repo is already clean enough, report that briefly and stop.
- If the real bottleneck is unclear, prioritize validation design and reproducibility before code churn.
- The repo's own Python version does not control the `desloppify` backend; the tool is provisioned in its own managed environment.
