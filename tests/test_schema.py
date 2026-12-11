from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from editais_agent.schema import Edital, Modalidade


def test_parses_brazilian_formats_into_typed_fields() -> None:
    edital = Edital.model_validate(
        {
            "orgao": "  Prefeitura Municipal de Exemplo ",
            "cnpj_orgao": "11.222.333/0001-81",
            "modalidade": "pregao",
            "valor_estimado": "R$ 125.000,00",
            "data_abertura": "14/03/2026",
        }
    )
    assert edital.orgao == "Prefeitura Municipal de Exemplo"
    assert edital.cnpj_orgao == "11222333000181"
    assert edital.modalidade is Modalidade.PREGAO
    assert edital.valor_estimado == Decimal("125000.00")
    assert edital.data_abertura == date(2026, 3, 14)


def test_accepts_plain_decimal_strings_from_json() -> None:
    assert Edital(valor_estimado=Decimal("125000.00")).valor_estimado == Decimal("125000.00")
    assert Edital.model_validate({"valor_estimado": "125000.00"}).valor_estimado == Decimal(
        "125000.00"
    )


def test_every_field_is_optional_so_the_extractor_can_abstain() -> None:
    assert Edital().model_dump(exclude_none=True) == {}


def test_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        Edital.model_validate({"orgao": "X", "prazo": "30 dias"})


def test_rejects_unknown_procurement_type() -> None:
    with pytest.raises(ValidationError):
        Edital.model_validate({"modalidade": "tomada_de_precos"})


def test_is_immutable() -> None:
    edital = Edital(orgao="X")
    with pytest.raises(ValidationError):
        edital.orgao = "Y"  # type: ignore[misc]
