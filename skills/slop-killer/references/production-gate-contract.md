# Production Gate Contract

Apply an Airlock-style production gate to the repo.

Use:

- `production-code-audit`
- `systematic-debugging`
- `testing-patterns`
- `research-engineer`

as needed.

Inspect recent changes and current repo state. Flag:

- production-readiness blockers
- likely bugs
- measurable performance regressions

Ground every claim in concrete repo evidence such as:

- diffs
- failing tests
- CI config
- benchmarks
- traces
- timings
- flamegraphs

Prioritize the highest-leverage blockers first.

Recommend the smallest safe fix or the next concrete measurement when evidence is missing.

Do not invent failures or regressions.

## Exit States

### Pass

- relevant checks passed
- no material blockers remain
- any code changes are intentional and minimal
- repo is safe to commit and push

### Stop Without Push

- unrelated dirty worktree would be swept into the commit
- validation surface is missing and the next measurement must be designed first
- the blocker requires a user decision
- auth or remote configuration prevents a trustworthy push

### Fix Then Push

- there are concrete, bounded blockers
- they can be fixed safely
- the relevant checks can be rerun and pass

