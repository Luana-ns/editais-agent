from datetime import date
from decimal import Decimal

import pytest

from editais_agent.normalize import is_valid_cnpj, normalize_cnpj, parse_br_date, parse_brl


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("R$ 1.234.567,89", Decimal("1234567.89")),
        ("R$1.000", Decimal("1000")),
        ("125000,5", Decimal("125000.5")),
        ("r$ 0,99", Decimal("0.99")),
        ("R$\u00a02.500,00", Decimal("2500.00")),
        ("-10,00", Decimal("-10.00")),
    ],
)
def test_parse_brl_accepts_brazilian_formats(text: str, expected: Decimal) -> None:
    assert parse_brl(text) == expected


@pytest.mark.parametrize("text", ["", "R$", "1,234.56", "12.34", "1.2345,00", "cem reais"])
def test_parse_brl_rejects_other_formats(text: str) -> None:
    with pytest.raises(ValueError, match="not a Brazilian currency amount"):
        parse_brl(text)


@pytest.mark.parametrize("text", ["14/03/2026", "2026-03-14", " 14/03/2026 "])
def test_parse_br_date(text: str) -> None:
    assert parse_br_date(text) == date(2026, 3, 14)


@pytest.mark.parametrize("text", ["03/14/2026", "31/02/2026", "março de 2026", ""])
def test_parse_br_date_rejects_invalid(text: str) -> None:
    with pytest.raises(ValueError, match="not a date"):
        parse_br_date(text)


def test_normalize_cnpj_strips_punctuation_and_uppercases() -> None:
    assert normalize_cnpj("12.abc.345/01de-35") == "12ABC34501DE35"


@pytest.mark.parametrize(
    "cnpj",
    [
        "11.222.333/0001-81",
        "11222333000181",
        "12.ABC.345/01DE-35",  # alphanumeric CNPJ (2026)
    ],
)
def test_valid_cnpj(cnpj: str) -> None:
    assert is_valid_cnpj(cnpj)


@pytest.mark.parametrize(
    "cnpj",
    [
        "11.222.333/0001-82",  # wrong check digit
        "00.000.000/0000-00",  # repeated digits
        "11.111.111/1111-11",
        "1122233300018",  # too short
        "12.ABC.345/01DE-3A",  # check digits must be numeric
        "",
    ],
)
def test_invalid_cnpj(cnpj: str) -> None:
    assert not is_valid_cnpj(cnpj)
