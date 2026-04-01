# AutoResearch Handoff

When the council finishes, convert it into an execution packet for `autoresearch-playbook`.

## Default Downstream Choice

Unless the project already has a stable benchmark, trusted holdout, or production-grade eval package, the default downstream variant should be:

- `evidence-to-model-loop`

Reason:

- most open-ended research failures are not ready for raw metric optimization yet
- the first bottleneck is usually evidence quality, framing quality, representation quality, or evaluation quality
- forcing an `ml-experiment-loop` too early creates false wins

Use `deep-researcher` only as optional offline support for supplemental literature collection. It is not the default council handoff.

## Required Fields

- `variant`: which autoresearch loop to use
- `objective`: one measurable target
- `baseline`: current score or current failure pattern
- `evaluation_harness`: exact command, dataset split, or review package
- `mutation_units`: what can change per iteration
- `first_experiments`: 3 to 5 bounded experiments
- `keep_rule`: what counts as a win
- `revert_rule`: what invalidates the idea
- `risk_checks`: leakage, reward hacking, invalid proxies, broken assumptions

## For Model-Debugging Questions

The handoff should usually prefer:

- evaluation fixes before model churn
- data and feature fixes before architecture churn
- evidence-table fixes before predictive tuning when literature mining is involved
- direct evidence tables before narrative summaries
- bounded experiments before broad redesigns

## Example Shape

```text
AutoResearch Handoff
- Variant: evidence-to-model-loop
- Objective: improve a target artifact without inventing unsupported claims or overfitting weak evidence
- Baseline: sparse or inconsistent evidence, unstable factor or feature coverage, weak evaluation trust
- Evaluation harness: held-out validation split plus manual audit of factor provenance
- Mutation units:
  1. schema change
  2. extraction rule change
  3. factor normalization rule
  4. simple model change
- First experiments:
  1. normalize factor ontology and collapse duplicates
  2. add confidence weighting from literature evidence
  3. compare logistic baseline vs hierarchical Bayesian baseline
  4. audit calibration and subgroup instability
```
