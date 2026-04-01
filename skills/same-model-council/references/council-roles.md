# Council Roles

Use the role pack that matches the detected autoresearch variant.

## General Rules

- Each agent gets a distinct role and output contract.
- Each agent should challenge the others, not echo them.
- At least one agent must hunt for invalid assumptions and reward hacking.
- For current or unstable facts, the evidence-oriented agent must browse.
- Default to epistemic roles that transfer across domains; do not make the role pack disease-specific, benchmark-specific, or repo-specific unless the task clearly requires it.
- Each agent should own a bounded evidence charter so the council does not duplicate the same search work.

## Default Research Role Pack

Use this by default for:

- `evidence-to-model-loop`
- `ml-experiment-loop`
- `literature-extraction-loop`
- `research-planning-loop`

Roles:

- `Evidence Agent`: gather the strongest direct evidence, separate direct vs contextual evidence, and build a citation-grounded factor or claim table
- `Validity Skeptic`: attack confounding, leakage, endpoint mismatch, construct mismatch, selection bias, transportability limits, and missingness
- `Representation / Modeling Agent`: decide what can actually be encoded from the available evidence or data, and what model or artifact is justified
- `Evaluation / Failure Agent`: explain why the current approach is failing, which checks must happen first, and what would count as a false win

## Variant Emphasis Notes

### `evidence-to-model-loop`

- `Evidence Agent`: prioritize direct evidence, provenance, and factor normalization
- `Validity Skeptic`: prioritize confounding, endpoint mismatch, and external validity
- `Representation / Modeling Agent`: prioritize evidence-table structure, priors, aggregation, and sparse-model design
- `Evaluation / Failure Agent`: prioritize validation design, calibration, and subgroup instability

### `ml-experiment-loop`

- `Evidence Agent`: inspect baselines, ablations, and comparable systems
- `Validity Skeptic`: inspect leakage, feature contamination, and reward hacking
- `Representation / Modeling Agent`: inspect representation, features, and justified model complexity
- `Evaluation / Failure Agent`: inspect holdout design, metric stability, and failure clusters

### `literature-extraction-loop`

- `Evidence Agent`: inspect retrieval coverage and provenance completeness
- `Validity Skeptic`: inspect schema ambiguity, conflict handling, and duplicate risks
- `Representation / Modeling Agent`: inspect canonical schema and extraction targets
- `Evaluation / Failure Agent`: inspect audit sampling, precision, and coverage measurement

### `research-planning-loop`

- `Evidence Agent`: inspect the strongest existing support for the idea
- `Validity Skeptic`: inspect weak assumptions and hidden blockers
- `Representation / Modeling Agent`: inspect the right artifact to build first
- `Evaluation / Failure Agent`: inspect what measurable gate is needed before iteration starts

## Role Pack: `code-optimization-loop`

- `Profiler`
- `Correctness Skeptic`
- `Benchmark Auditor`
- `Mutation Planner`

## Peer-Critique Round

After first-round outputs:

1. Give each agent short anonymized summaries from the others.
2. Ask for:
   - the strongest valid point from another agent
   - the weakest assumption across the council
   - the one experiment or audit that should happen first
3. Chairman synthesis happens locally in the main thread.
