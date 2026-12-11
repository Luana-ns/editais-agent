"""Deterministic validation of an extracted notice.

The validator never calls a model. Its issues are used three ways: as
feedback for the extractor's retry, to route a notice to human review, and
as an evaluator in the golden-set evals.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum

from editais_agent.normalize import is_valid_cnpj
from editais_agent.schema import Edital

REQUIRED_FIELDS: tuple[str, ...] = ("orgao", "modalidade", "objeto")
EARLIEST_OPENING_DATE = date(2000, 1, 1)
MAX_DAYS_AHEAD = 2 * 365


class IssueCode(StrEnum):
    MISSING = "missing"
    INVALID_CNPJ = "invalid_cnpj"
    NON_POSITIVE_AMOUNT = "non_positive_amount"
    DATE_OUT_OF_RANGE = "date_out_of_range"


@dataclass(frozen=True, slots=True)
class Issue:
    field: str
    code: IssueCode
    message: str


def validate_edital(edital: Edital, *, today: date | None = None) -> list[Issue]:
    """Return every rule the notice breaks, in field order. Empty means valid.

    ``today`` is the reference date for the opening-date range; it defaults
    to the current date and is a parameter so results are reproducible.
    """
    reference = today or date.today()
    issues = [
        Issue(name, IssueCode.MISSING, f"{name} is required but was not extracted")
        for name in REQUIRED_FIELDS
        if getattr(edital, name) is None
    ]

    if edital.cnpj_orgao is not None and not is_valid_cnpj(edital.cnpj_orgao):
        issues.append(Issue("cnpj_orgao", IssueCode.INVALID_CNPJ, "CNPJ check digits don't match"))

    if edital.valor_estimado is not None and edital.valor_estimado <= 0:
        issues.append(
            Issue(
                "valor_estimado",
                IssueCode.NON_POSITIVE_AMOUNT,
                "estimated value must be greater than zero",
            )
        )

    latest = reference + timedelta(days=MAX_DAYS_AHEAD)
    if edital.data_abertura is not None and not (
        EARLIEST_OPENING_DATE <= edital.data_abertura <= latest
    ):
        issues.append(
            Issue(
                "data_abertura",
                IssueCode.DATE_OUT_OF_RANGE,
                f"opening date must be between {EARLIEST_OPENING_DATE} and {latest}",
            )
        )

    return issues
