# ADR 0005: Extractor, validator and router, not a large multi-agent system

**Status:** accepted

**Context:** Each extra agent adds cost, latency and failure modes.

**Decision:** Three roles with clear inputs and outputs, and at most one retry guided by the validator's issues. A new role is added only if the golden set shows a gain worth its cost.

**Consequences:** The loop is bounded, testable and easy to explain. The decision is revisited with eval data.
