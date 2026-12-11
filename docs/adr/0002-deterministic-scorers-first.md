# ADR 0002: Deterministic evaluators first

**Status:** accepted

**Context:** LLM judges cost money, add noise and have known biases. Every v0 field can be checked by rules.

**Decision:** Evaluators are deterministic. An LLM judge may be added later for free-text quality, only after its agreement with human labels is measured and published.

**Consequences:** Gates are cheap, fast and reproducible.
