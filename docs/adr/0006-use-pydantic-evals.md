# ADR 0006: Build evals on Pydantic Evals instead of a custom framework

**Status:** accepted

**Context:** Several open-source tools already run datasets of cases with deterministic and custom evaluators, and some already gate CI. Writing another framework would duplicate them.

**Decision:** Use Pydantic Evals for datasets, cases and evaluators. This repository adds only what's specific to it: the golden set, domain evaluators, the paired comparison with `main` and the CI gate.

**Consequences:** Less code to maintain, a standard API for contributors, and the project's value stays in the agent and the evaluation method. The framework is still in beta, so its version is pinned.
