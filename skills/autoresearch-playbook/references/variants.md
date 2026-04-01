# AutoResearch Variants

This skill distills the two `awesome-autoresearch` repos into a small set of reusable loop shapes.

## `code-optimization-loop`

Best for:

- runtime or latency reduction
- memory or allocation reduction
- build or test speed improvements
- benchmark-driven systems work

Loop:

1. Choose one hotspot file or function.
2. Run one reproducible benchmark package.
3. Keep only if the metric improves and tests still pass.
4. Revert otherwise.

Use this for work inspired by Liquid optimization, kernel optimization, or benchmark-first systems tuning.

## `benchmark-hardening-loop`

Best for:

- agent or app quality hardening
- reducing regressions and flaky behavior
- guardrail optimization where the metric is test-pack based

Loop:

1. Build a stable eval set first.
2. Mutate one behavior, policy, prompt, or narrow code slice.
3. Re-run the eval set and compare against baseline.
4. Keep only if the quality delta is real and no holdout cases regress.

Use this when the project has tests and evals but not a clean throughput-style benchmark.

## `ml-experiment-loop`

Best for:

- supervised learning, ranking, forecasting, or tabular ML
- hyperparameter and feature engineering
- architecture and training-pipeline improvement

Loop:

1. Lock the dataset split and evaluation script.
2. Change one thing per iteration: feature, preprocessing step, model family, objective, or data filter.
3. Run the eval package.
4. Keep only if the score improves on a trusted holdout and is not reward hacking.

Use this for Driveline-style modeling, AIDE-like ML engineering, or benchmarked model work.

## `literature-extraction-loop`

Best for:

- systematic or semi-systematic literature review
- source extraction and evidence tabulation
- building structured factor tables from papers

Loop:

1. Define a strict extraction schema.
2. Retrieve and extract into a structured table with provenance.
3. Audit duplicates, conflicts, missing fields, and extraction errors.
4. Keep schema or pipeline changes only if coverage and quality improve.

Use this when the main bottleneck is not model code but evidence collection and normalization.

## `evidence-to-model-loop`

Best for:

- literature-mined factor models
- sparse scientific or clinical data
- projects where papers inform features, priors, or causal structure
- most same-model-council handoffs where the evidence base or evaluation design is still uncertain

Loop:

1. Build the evidence table first: factor, direction, population, measurement, effect size, confidence, provenance.
2. Check sparsity, overlap, and external validity before fitting heavier models.
3. Use aggregation, priors, hierarchical structure, or proxy variables where direct observations are scarce.
4. Optimize the predictive model only after the evidence layer is stable.

This is the right variant when the repo mixes literature work with modeling code.
It is also the default downstream variant from `same-model-council` unless a more specialized loop is already justified by a stable evaluation artifact.

## `research-planning-loop`

Best for:

- early-stage ideas
- weakly defined repos
- exploratory projects without a stable metric yet

Loop:

1. Define the measurable objective.
2. Define the mutation unit.
3. Define the evaluation harness.
4. Define the keep-or-revert rule.
5. Only then begin iterative optimization.

Use this when the repo has ideas but no stable scoring function.
