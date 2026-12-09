
from decimal import Decimal, ROUND_HALF_UP


def calculate_fee(amount):
    amount = Decimal(str(amount))

    percentage_fee = amount * Decimal("0.03")

    final_fee = max(percentage_fee, Decimal("2.00"))

    return final_fee.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )
