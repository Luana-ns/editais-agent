# ADR 0004: Replay mode for pull requests from forks

**Status:** accepted

**Context:** Live evals need API keys. GitHub doesn't give secrets to workflows triggered by forks, and running fork code with secrets via `pull_request_target` is a known supply-chain risk.

**Decision:** Fork PRs run evals in replay mode, with model responses served from recordings keyed by request hash. Live runs happen only for branches in this repository, on merge and nightly.

**Consequences:** Contributors get feedback without secrets. A request with no recording is reported as "not evaluated", never as a pass.
