# Codex Skills Automations

Reusable Codex assets for:

- generalized research-council workflows
- autoresearch handoff patterns
- Airlock-style production gates with `desloppify`
- production-readiness and regression automations
- repo-level Airlock bootstrap files

## Contents

- [skills/same-model-council](D:/Codex-Skills-Automations/skills/same-model-council)
  Generalized same-model council with default handoff into `evidence-to-model` autoresearch.
- [skills/autoresearch-playbook](D:/Codex-Skills-Automations/skills/autoresearch-playbook)
  Codex-native autoresearch variants and execution rules.
- [skills/slop-killer](D:/Codex-Skills-Automations/skills/slop-killer)
  Windows-safe Airlock-style production gate with automatic `desloppify` provisioning, grounded bug/perf hardening, and safe auto-push rules.
- [automations/production-gate](D:/Codex-Skills-Automations/automations/production-gate)
  Template automation for production hardening, likely bugs, and performance regressions.
- [templates/airlock-template](D:/Codex-Skills-Automations/templates/airlock-template)
  Reusable `.airlock` workflow and gate scripts.
- [scripts/bootstrap-airlock.ps1](D:/Codex-Skills-Automations/scripts/bootstrap-airlock.ps1)
  PowerShell bootstrap that scaffolds `.airlock` into GitHub repos that do not already have it.
- [git-hooks/pre-push](D:/Codex-Skills-Automations/git-hooks/pre-push)
  Global Git pre-push hook that invokes the bootstrap once per repo.

## Default Research Architecture

The intended default is:

1. `same-model-council`
2. `autoresearch-playbook`
3. `evidence-to-model-loop`

`deep-researcher` is optional offline support rather than the default path.

## Production Gate Architecture

For code-quality and pre-push hardening on Windows, the intended path is:

1. `slop-killer`
2. `desloppify`
3. targeted validation
4. safe commit and push

`slop-killer` provisions `desloppify` into an isolated tool environment so the repo's own Python version does not need to satisfy the tool's runtime requirement.

## Airlock Bootstrap

This repo also contains a generic Airlock bootstrap pattern.

Important:

- Upstream Airlock is currently macOS-only.
- The bootstrap here only scaffolds the repo-side `.airlock` files on this Windows machine.
- On a supported machine with Airlock installed, run `airlock init` inside the repo to activate the local Git gate.

To scaffold manually:

```powershell
powershell -ExecutionPolicy Bypass -File ".\scripts\bootstrap-airlock.ps1" -RepoRoot "C:\path\to\repo"
```

The global `pre-push` hook is designed to:

- detect GitHub repos
- scaffold `.airlock` on first push if missing
- abort that push once so the generated files can be reviewed and committed

Windows note:

- on this machine, Git for Windows' bundled `sh` is currently failing before hook logic runs
- the bootstrap script itself works, but the global hook cannot be relied on until that shell issue is fixed
- if that happens, run the bootstrap manually with `scripts/bootstrap-airlock.ps1`

## Suggested Import Pattern

Copy the skill directories into your Codex skill home and adapt the automation template to your repo path:

- `skills/same-model-council`
- `skills/autoresearch-playbook`
- `skills/slop-killer`
- `automations/production-gate/automation.toml`

For repo-level Git gating, copy or adapt:

- `templates/airlock-template/.airlock`
- `scripts/bootstrap-airlock.ps1`
- `git-hooks/pre-push`
