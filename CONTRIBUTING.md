# Contributing

Thanks for your interest! The project is pre-alpha. Useful contributions right now are issues about real notices the agent should handle and new golden-set cases.

## Development

```bash
uv sync
uv run pytest            # unit tests need no API keys
uv run ruff check . && uv run ruff format --check .
uv run mypy
```

## Pull requests

- One topic per PR, with tests.
- Commits follow [Conventional Commits](https://www.conventionalcommits.org/).
- A golden-set label change needs a reason in the PR description.
- A prompt, model or tool change must include the eval report.
- Significant design decisions get an ADR in `docs/adr/`.
