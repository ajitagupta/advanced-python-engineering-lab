from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def add_vat(net: Decimal, rate: Decimal) -> Decimal:
    """Return the gross amount (net plus VAT), rounded to cents."""
    if net < 0:
        raise ValueError("net amount must not be negative")
    gross = net * (1 + rate)
    return gross.quantize(CENT, rounding=ROUND_HALF_UP)
