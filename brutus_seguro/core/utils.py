from decimal import ROUND_HALF_UP, Decimal


def cuantizar_dinero(valor):
    """Normaliza montos; evita artefactos de float en agregados (p. ej. SQLite)."""
    if valor is None:
        return Decimal("0.00")
    if isinstance(valor, Decimal):
        d = valor
    else:
        d = Decimal(str(valor))
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
