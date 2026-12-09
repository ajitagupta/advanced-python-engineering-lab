from decimal import Decimal

import pytest
from foundation.vat import add_vat


def test_adds_swiss_standard_rate() -> None:
    assert add_vat(Decimal("100.00"), Decimal("0.081")) == Decimal("108.10")


def test_rounds_to_cents() -> None:
    assert add_vat(Decimal("9.99"), Decimal("0.081")) == Decimal("10.80")


def test_rejects_negative_amount() -> None:
    with pytest.raises(ValueError):
        add_vat(Decimal("-1.00"), Decimal("0.081"))
