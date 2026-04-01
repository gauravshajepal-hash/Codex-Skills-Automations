---
name: same-model-council
description: "Run a three-stage council using multiple spawned agents on the same model to diagnose problems, review evidence, search for examples, and synthesize an actionable plan. Use when the user wants a debate, peer review, or a strong plan for autoresearch."
---

# Same-Model Council

Use this skill when the user wants council-style reasoning but prefers spawned agents on the same model rather than multiple external models.

This skill adapts the useful structure of `llm-council-plus` to Codex:

1. independent analysis
2. peer critique
3. chairman synthesis

It is designed to pair primarily with `autoresearch-playbook` and `research-engineer`.
`deep-researcher` is optional offline support, not the default path.

## When To Use

- "why is my model not performing?"
- "have multiple agents debate this"
- "use a council"
- "review my approach from different angles"
- "turn the council output into an autoresearch plan"

## Important Limitation

Same-model councils are less diverse than true multi-model councils. To reduce correlation, enforce:

- different roles
- different evidence focus
- a structured peer-critique round
- explicit disagreement hunting
- bounded research charters so agents do not duplicate the same search work

Do not pretend this gives true model diversity. It gives disciplined perspective diversity.

## Workflow

1. Run `scripts/prepare_council_brief.py` on the current repo and the user question.
2. Read `references/council-roles.md` and default to the generalized research council unless a clearly specialized code or benchmark role pack is better.
3. Spawn 3 to 5 subagents using the same model as the current session.
4. Give each agent a distinct role, evidence target, and output contract.
5. Each agent should inspect the repo first, then gather only the external evidence that matches its role.
6. Collect their first-round analyses.
7. Run a second round where agents critique the other analyses for omissions, weak assumptions, invalid experiments, and misleading evidence.
8. Synthesize the final answer locally as chairman.
9. By default, hand the result to `autoresearch-playbook`, usually as an `evidence-to-model-loop` unless a stable benchmark or trusted holdout already exists.
10. Use `deep-researcher` only when the council explicitly needs offline or batched literature collection beyond what the agents can gather directly.

## Same-Model Rule

When spawning agents, do not set a different `model` unless the user explicitly asks for it. Let subagents inherit the current model so the council is same-model by construction.

## Preferred Inputs

Use the briefing script first:

```powershell
python "C:\Users\gaura\.codex\skills\same-model-council\scripts\prepare_council_brief.py" . --question "Why is my model not performing?"
```

If you want structured output:

```powershell
python "C:\Users\gaura\.codex\skills\same-model-council\scripts\prepare_council_brief.py" . --question "Why is my model not performing?" --json
```

## Council Output

The final answer should include:

- the strongest hypotheses
- evidence for and against each hypothesis
- checks the council agrees must happen first
- interventions worth trying
- interventions to avoid
- a direct evidence table
- a contextual evidence table
- an `AutoResearch Handoff` with variant, evaluation harness, mutation units, and first experiments

## Pairing

- With `autoresearch-playbook`: the default downstream execution path. Prefer `evidence-to-model-loop` unless the evaluation artifact is already stable enough for a narrower loop.
- With `deep-researcher`: optional offline support for batched literature collection or supplemental retrieval, not the default reasoning path.
- With `research-engineer`: tighten rigor on evaluation design and correctness.
