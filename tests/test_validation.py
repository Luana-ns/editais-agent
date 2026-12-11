from datetime import date
from decimal import Decimal

import pytest

from editais_agent.schema import Edital, Modalidade
from editais_agent.validation import IssueCode, validate_edital

TODAY = date(2026, 12, 11)
VALID = Edital(
    orgao="Prefeitura Municipal de Exemplo",
    cnpj_orgao="11222333000181",
    modalidade=Modalidade.PREGAO,
    numero="12/2026",
    objeto="Aquisição de material de escritório",
    valor_estimado=Decimal("125000.00"),
    data_abertura=date(2027, 1, 20),
)


def codes(edital: Edital) -> list[tuple[str, IssueCode]]:
    return [(issue.field, issue.code) for issue in validate_edital(edital, today=TODAY)]


def test_valid_notice_has_no_issues() -> None:
    assert validate_edital(VALID, today=TODAY) == []


def test_reports_each_missing_required_field() -> None:
    assert codes(Edital()) == [
        ("orgao", IssueCode.MISSING),
        ("modalidade", IssueCode.MISSING),
        ("objeto", IssueCode.MISSING),
    ]


def test_optional_fields_may_be_missing() -> None:
    edital = VALID.model_copy(
        update={"cnpj_orgao": None, "numero": None, "valor_estimado": None, "data_abertura": None}
    )
    assert codes(edital) == []


def test_invalid_cnpj() -> None:
    edital = VALID.model_copy(update={"cnpj_orgao": "11222333000182"})
    assert codes(edital) == [("cnpj_orgao", IssueCode.INVALID_CNPJ)]


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-1.00")])
def test_non_positive_amount(amount: Decimal) -> None:
    edital = VALID.model_copy(update={"valor_estimado": amount})
    assert codes(edital) == [("valor_estimado", IssueCode.NON_POSITIVE_AMOUNT)]


@pytest.mark.parametrize("opening", [date(1999, 12, 31), date(2029, 1, 1)])
def test_opening_date_out_of_range(opening: date) -> None:
    edital = VALID.model_copy(update={"data_abertura": opening})
    assert codes(edital) == [("data_abertura", IssueCode.DATE_OUT_OF_RANGE)]


def test_reports_all_issues_together_in_field_order() -> None:
    edital = Edital(cnpj_orgao="11222333000182", valor_estimado=Decimal("0"))
    assert codes(edital) == [
        ("orgao", IssueCode.MISSING),
        ("modalidade", IssueCode.MISSING),
        ("objeto", IssueCode.MISSING),
        ("cnpj_orgao", IssueCode.INVALID_CNPJ),
        ("valor_estimado", IssueCode.NON_POSITIVE_AMOUNT),
    ]
