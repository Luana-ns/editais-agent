"""Domain model for the fields extracted from a procurement notice."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from editais_agent.normalize import normalize_cnpj, parse_br_date, parse_brl


class Modalidade(StrEnum):
    """Procurement types defined by Law 14.133/2021, art. 28."""

    PREGAO = "pregao"
    CONCORRENCIA = "concorrencia"
    CONCURSO = "concurso"
    LEILAO = "leilao"
    DIALOGO_COMPETITIVO = "dialogo_competitivo"


class Edital(BaseModel):
    """Fields extracted from one notice.

    Every field is optional: when a field is not in the document the
    extractor must return ``None`` instead of guessing. Whether a missing
    field is acceptable is decided by the validator, not by the schema.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    orgao: str | None = Field(default=None, min_length=1, description="Contracting agency")
    cnpj_orgao: str | None = Field(default=None, description="Agency CNPJ, digits only")
    modalidade: Modalidade | None = None
    numero: str | None = Field(default=None, min_length=1, description="Notice number")
    objeto: str | None = Field(default=None, min_length=1, description="What is being procured")
    valor_estimado: Decimal | None = Field(default=None, description="Estimated value in BRL")
    data_abertura: date | None = Field(default=None, description="Date the bids are opened")

    @field_validator("cnpj_orgao", mode="before")
    @classmethod
    def _normalize_cnpj(cls, value: Any) -> Any:
        return normalize_cnpj(value) if isinstance(value, str) else value

    @field_validator("valor_estimado", mode="before")
    @classmethod
    def _parse_brl(cls, value: Any) -> Any:
        if isinstance(value, str) and ("," in value or "R$" in value.upper()):
            return parse_brl(value)
        return value

    @field_validator("data_abertura", mode="before")
    @classmethod
    def _parse_date(cls, value: Any) -> Any:
        return parse_br_date(value) if isinstance(value, str) else value
