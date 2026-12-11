# editais-agent

An LLM agent that extracts and validates structured data from Brazilian public procurement notices (*editais*), with MCP tools and golden-set evals that gate every pull request.

> **Status: pre-alpha, built in public.** Items marked *(planned)* don't exist yet. See the [roadmap](docs/plano.md#3-roadmap).

## Why this project

Procurement notices are long, inconsistent PDFs: scanned pages, many lots, amounts written out in words, fields that are simply missing. Extracting a handful of fields reliably is a realistic agent problem, and the same shape appears in logistics, finance, legal and insurance documents.

The project is also about **how** to ship an agent safely. Changing a prompt, a model or a tool is a code change, so every pull request runs the agent against a versioned golden set, compares each case with `main`, and fails the check when quality, cost or latency regress.

## What it does

| Part | What it does | Status |
|---|---|---|
| Domain model | Pydantic schema for the fields of a notice and the procurement types of Law 14.133/2021 | in progress |
| Deterministic validator | CNPJ check digit, positive amounts, valid dates, required fields; returns machine-readable issues | in progress |
| Extractor agent | Reads the PDF through tools and proposes the fields | planned |
| Orchestration | Validator feedback drives at most one retry; a router accepts, retries or sends to human review | planned |
| MCP server | Exposes the same tools (`read_pages`, `search_text`, `validate_fields`) to any MCP client | planned |
| Evals in CI | Golden set with [Pydantic Evals](https://ai.pydantic.dev/evals/), paired comparison with `main`, gate on quality, cost and latency | planned |

**Fields (v0):** `orgao`, `cnpj_orgao`, `modalidade`, `numero`, `objeto`, `valor_estimado`, `data_abertura`.

## Documentation

- [Architecture](docs/architecture.md): components, CI flow and the agent, with diagrams
- [Evaluation methodology](docs/evals.md): how the golden set is built and how a PR is compared with `main`
- [Architecture decision records](docs/adr/)
- [Project plan (pt-BR)](docs/plano.md)
- [Contributing](CONTRIBUTING.md)

## License

[MIT](LICENSE)
