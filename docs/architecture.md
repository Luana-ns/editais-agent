# Architecture

The repository has three parts:

1. **The agent** (`src/editais_agent/`): domain model, deterministic validator, tools, extractor and orchestration.
2. **The MCP server** (`src/editais_agent/mcp_server/`): the same tools, exposed to any MCP client.
3. **The evals** (`evals/`): golden set, evaluators and the CI gate, built on [Pydantic Evals](https://ai.pydantic.dev/evals/) ([ADR 0006](adr/0006-use-pydantic-evals.md)).

## 1. Context

```mermaid
flowchart LR
    user([Person or MCP client]) -- PDF --> agent[editais-agent]
    agent -- tool calls --> llm[(LLM provider)]
    agent -- valid JSON --> out[(Structured data)]
    agent -- low confidence --> review[Human review queue]
    dev([Developer]) -- opens PR --> gh[GitHub Actions]
    gh -- runs golden set --> agent
    gh -- report + check status --> dev
```

## 2. The agent

```mermaid
flowchart LR
    pdf[/Notice PDF/] --> ext
    subgraph agent[editais_agent]
        ext[Extractor<br/>LLM + tools] --> val[Validator<br/>deterministic rules]
        val -- issues as feedback,<br/>max 1 retry --> ext
        val --> router{Router}
    end
    router -- no issues --> out[(Edital JSON)]
    router -- issues remain --> human[Human review queue]
    subgraph tools[Tools]
        t1[read_pages]
        t2[search_text]
        t3[validate_fields]
    end
    ext -. calls .-> tools
    mcp[MCP server] -. exposes .-> tools
```

| Component | Responsibility | Key decision |
|---|---|---|
| Domain model | Typed fields, normalization of Brazilian dates and amounts | One source of truth for the schema, the validator, the tools and the evals |
| Validator | Returns a list of issues (`field`, `code`, `message`); never calls an LLM | Deterministic, so it's cheap, testable and usable as an eval |
| Extractor | Reads pages through tools and fills the schema with structured output | The model never sees more of the PDF than it asks for |
| Router | Accepts, retries once with the validator's issues, or sends to review | Bounded loop: no infinite retries, predictable cost ([ADR 0005](adr/0005-small-orchestration.md)) |
| MCP server | Same tool functions as the agent | Tools are tested once and reused |

## 3. What happens on a pull request *(planned)*

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant GH as GitHub Actions
    participant Ev as evals/
    participant Ag as Agent
    participant S as Artifacts
    Dev->>GH: push to PR
    GH->>GH: lint, types, unit tests (no API keys)
    GH->>S: download latest baseline from main
    GH->>Ev: run smoke subset (full set with label "eval:full")
    Ev->>Ag: each golden case
    Ag-->>Ev: output, tokens, latency
    Ev->>Ev: score, pair with baseline, apply policy
    Ev->>GH: PR comment + check status
    Note over GH,S: a full run on main becomes the new baseline
```

- **Cost:** PRs run the `smoke` subset; the full set runs on a label, on merge and nightly. Model responses are cached.
- **Fork safety:** fork PRs don't get secrets, so they run in replay mode against recorded responses. The workflow never runs fork code with secrets through `pull_request_target` ([ADR 0004](adr/0004-fork-safety-replay-mode.md)).

## 4. Repository layout

```text
editais-agent/
├── src/editais_agent/
│   ├── schema.py          # Edital model, Modalidade
│   ├── normalize.py       # Brazilian money and date parsing
│   ├── validation.py      # deterministic validator
│   ├── tools.py           # read_pages, search_text  (planned)
│   ├── agent.py           # extractor, router        (planned)
│   └── mcp_server/        # MCP server               (planned)
├── evals/                 # golden set, evaluators, gate (planned)
├── tests/                 # unit tests, no API keys
└── docs/
```

## 5. Stack

Python 3.12+, `uv`, Pydantic, `pypdf`, the official MCP Python SDK, Pydantic Evals, `ruff`, `mypy` (strict) and `pytest`. The model provider sits behind one function, so it can be swapped.
