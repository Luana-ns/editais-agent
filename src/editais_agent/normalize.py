"""Parsing of Brazilian formats found in procurement notices.

All functions are pure and raise ``ValueError`` on input they can't parse,
so callers decide whether a bad value is an error or a missing field.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

_BRL_PREFIX = re.compile(r"^\s*R\$\s*", re.IGNORECASE)
_BRL_NUMBER = re.compile(r"^-?\d{1,3}(\.\d{3})*(,\d{1,2})?$|^-?\d+(,\d{1,2})?$")
_CNPJ_SEPARATORS = re.compile(r"[.\-/\s]")
_CNPJ_SHAPE = re.compile(r"^[0-9A-Z]{12}\d{2}$")
_CNPJ_WEIGHTS = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)


def parse_brl(text: str) -> Decimal:
    """Parse an amount written in Brazilian format, such as ``"R$ 1.234.567,89"``.

    Thousands use dots and decimals use a comma. Spaces, including
    non-breaking ones, are ignored.
    """
    cleaned = _BRL_PREFIX.sub("", text).replace("\u00a0", "").replace(" ", "")
    if not _BRL_NUMBER.match(cleaned):
        raise ValueError(f"not a Brazilian currency amount: {text!r}")
    try:
        return Decimal(cleaned.replace(".", "").replace(",", "."))
    except InvalidOperation as exc:  # pragma: no cover - guarded by the regex
        raise ValueError(f"not a Brazilian currency amount: {text!r}") from exc


def parse_br_date(text: str) -> date:
    """Parse ``"14/03/2026"`` (day first) or ISO ``"2026-03-14"``."""
    value = text.strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"not a date in DD/MM/YYYY or ISO format: {text!r}")


def normalize_cnpj(text: str) -> str:
    """Strip punctuation and upper-case a CNPJ, without validating it."""
    return _CNPJ_SEPARATORS.sub("", text).upper()


def is_valid_cnpj(text: str) -> bool:
    """Check a CNPJ's shape and check digits.

    Supports the alphanumeric CNPJ introduced by the Brazilian Federal
    Revenue in 2026: the first 12 characters may be letters, each worth its
    ASCII code minus 48, and the two check digits stay numeric.
    """
    cnpj = normalize_cnpj(text)
    if not _CNPJ_SHAPE.match(cnpj) or len(set(cnpj)) == 1:
        return False
    values = [ord(char) - 48 for char in cnpj]
    for position in (12, 13):
        weights = _CNPJ_WEIGHTS[13 - position :]
        total = sum(v * w for v, w in zip(values[:position], weights, strict=True))
        remainder = total % 11
        expected = 0 if remainder < 2 else 11 - remainder
        if values[position] != expected:
            return False
    return True
