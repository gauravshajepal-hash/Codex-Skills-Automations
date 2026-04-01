# Upstream Pattern

This skill is adapted from `jacob-bd/llm-council-plus`.

The upstream project contributes the useful structure:

1. Stage 1: independent responses
2. Stage 2: peer review and ranking
3. Stage 3: chairman synthesis

The Codex version intentionally removes the web app and multi-provider assumptions. In exchange, it gains:

- same-model spawned agents
- repo-aware briefing
- direct composition with `autoresearch-playbook`
- direct composition with `deep-researcher`

This makes it better suited for iterative coding and research work inside Codex.
