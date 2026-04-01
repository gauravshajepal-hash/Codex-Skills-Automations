# Sparse-Data Scientific Modeling

Use this note when the user is mining literature to build a model and the direct data is sparse.

## Core Point

Sparse data usually means the problem is upstream of model selection.

If the literature-derived factors are weak, inconsistent, or poorly normalized, an autoresearch loop that optimizes model score alone will thrash or reward hack. The loop should first optimize evidence quality.

## Better First Targets

- factor coverage across studies and populations
- extraction reproducibility
- effect-direction consistency
- provenance completeness
- conflict detection across papers
- external-validation readiness

## Good Evidence Schema

For each factor, capture at least:

- factor name
- outcome definition
- population or cohort
- study design
- measurement window
- direction of association
- effect size and uncertainty if available
- adjustment variables
- source provenance
- confidence or evidence strength

## Modeling Tactics When Data Is Sparse

- collapse synonymous factors into an ontology before fitting
- use literature-derived priors instead of pretending all features are equally known
- prefer simpler interpretable models first
- consider Bayesian or hierarchical models when group structure matters
- use proxy variables explicitly rather than hiding them in feature engineering
- separate evidence extraction validation from downstream predictive validation

## HIV Example

For an HIV factor-mining project, a stronger first loop is usually:

1. Extract and normalize known factors from the literature.
2. Build an evidence table with direction, confidence, and cohort context.
3. Identify which factors are actually observable in your downstream data.
4. Quantify sparsity and missingness by factor.
5. Only then decide whether the downstream task should be prediction, stratification, or hypothesis generation.

## When to Use `deep-researcher`

Pair this skill with `deep-researcher` when you need:

- broader retrieval across PubMed, bioRxiv, medRxiv, arXiv, OpenAlex, and related sources
- a cited report or project-start summary
- literature coverage before building the evidence table
