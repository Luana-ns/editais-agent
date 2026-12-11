# Evaluation methodology

A gate is only as trustworthy as its golden set and its comparison. This document is the contract for both.

## Golden set

Each case has an input PDF, the expected fields and tags:

```json
{"id": "edital-017", "pdf": "pdfs/edital-017.pdf", "expected": {"orgao": "Prefeitura Municipal de ...", "modalidade": "pregao", "valor_estimado": "125000.00", "data_abertura": "2026-03-14"}, "tags": ["smoke", "scanned", "multi_lot"]}
```

1. **Sources:** official open-data portals only. The data card records each source, the collection date and its terms of use. Documents with personal data are excluded.
2. **Coverage before volume:** about 30 cases chosen for variety (digital and scanned, one and many lots, missing estimated value, amounts in words), then about 60–100.
3. **Labeling:** a model may pre-fill labels; every label is checked by hand. A second pass on 15–20% of cases, days later, measures agreement; disagreements become written labeling rules.
4. **Split:** `dev` cases are used while improving the agent; `holdout` cases are only run by the gate.
5. **Versioning:** changing a label is a PR with a reason. Results from different golden-set versions are never compared.
6. **Real failures become cases:** every bug or human-review case is added to the set.

## Evaluators

| Evaluator | Type | Notes |
|---|---|---|
| Field accuracy | Deterministic | Exact for `modalidade`, normalized text for `orgao`/`objeto`, exact decimals for amounts, parsed dates |
| Schema and validator | Deterministic | Output parses into `Edital` and the validator reports no issues |
| Abstention | Deterministic | Returns `null` when a field is truly absent instead of inventing it |
| Tool use | Deterministic | Number of calls and repeated calls, to catch loops |
| Cost and latency | Measured | Per run, from token usage and wall time |

LLM judges are not used for v0: every field can be checked by rules ([ADR 0002](adr/0002-deterministic-scorers-first.md)).

## Comparing a PR with main

- **Paired:** each case is compared with itself on `main`; per-case regressions are always listed, even when the average improves.
- **Noise:** on the full set each case runs 3 times; a case that flips between runs is reported as unstable, not as a regression.
- **Confidence:** aggregate changes come with a paired bootstrap 95% interval. With 60 cases small changes are often noise, and the report says so.

## Gate policy

```yaml
gate:
  field_accuracy: {max_drop: 0.02}     # and the interval excludes zero
  valid_output:   {min: 1.0}
  cost_per_run:   {max_increase: 0.20}
  latency_p95:    {max_increase: 0.25}
  regressions:    {max: 0, on_tags: [critical]}
```

## Known limits

- The golden set measures the cases in it, not every notice in the country.
- Replay mode catches code regressions, not model or provider changes; only live runs do.
