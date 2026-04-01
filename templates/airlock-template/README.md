Generic Airlock bootstrap template for Codex-managed repos.

What this provides:
- `.airlock/workflows/main.yml`: a reusable Airlock workflow
- `.airlock/scripts/run-prod-gates.sh`: best-effort production-readiness checks
- `.airlock/scripts/run-perf-gates.sh`: best-effort performance-regression checks

Design goals:
- work across common stacks without repo-specific assumptions
- fail closed on real errors
- skip gracefully when a stack or benchmark surface is not present

Important:
- Airlock itself is currently macOS-only upstream.
- This bootstrap only scaffolds the repo-side files on this machine.
- On a supported machine with the Airlock CLI installed, run `airlock init` inside the repo to activate the local Git gate.
