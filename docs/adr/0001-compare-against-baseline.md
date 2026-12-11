# ADR 0001: Compare each PR against a baseline from main

**Status:** accepted

**Context:** A fixed threshold ("accuracy ≥ 0.90") hides what a change did: a PR can pass while breaking five cases, or fail because of noise.

**Decision:** Every full run on `main` is stored as the baseline. A PR is compared case by case with it, with confidence intervals and the list of regressed cases. Absolute floors remain only for invariants, such as valid output.

**Consequences:** The baseline must use the same golden-set version. It's stored as a CI artifact; if it's missing, the workflow runs `main` first.
