
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# Supported currencies and their decimal places
CURRENCIES = {
    "INR": 2,
    "USD": 2,
    "EUR": 2,
    "GBP": 2,
    "JPY": 0,
    "AED": 2,
    "CAD": 2,
    "AUD": 2,
    "SGD": 2
}


def validate_currency(currency):
    currency = currency.strip().upper()

    if currency not in CURRENCIES:
        raise ValueError("Unsupported currency")

    return currency


def convert_to_paise(amount, currency, exchange_rate):
    currency = validate_currency(currency)

    try:
        amount = Decimal(str(amount))
        exchange_rate = Decimal(str(exchange_rate))
    except (InvalidOperation, ValueError):
        raise ValueError("Invalid amount or exchange rate")

    if not amount.is_finite() or not exchange_rate.is_finite():
        raise ValueError("Amount and rate must be finite")

    if amount < 0:
        raise ValueError("Amount cannot be negative")

    if exchange_rate <= 0:
        raise ValueError("Exchange rate must be positive")

    if currency == "INR" and exchange_rate != Decimal("1"):
        raise ValueError("INR exchange rate must be 1")

    # Convert minor units into major currency units
    divisor = Decimal(10) ** CURRENCIES[currency]
    major_amount = amount / divisor

    # Convert into INR and then paise
    converted = major_amount * exchange_rate * 100

    return int(
        converted.quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def calculate_fee(amount_paise, fee_paise):
    if amount_paise < 0 or fee_paise < 0:
        raise ValueError("Amounts cannot be negative")

    if fee_paise > amount_paise:
        raise ValueError("Fee cannot exceed payment amount")

    return amount_paise - fee_paise


def reconcile(expected_paise, actual_paise):
    if expected_paise < 0 or actual_paise < 0:
        raise ValueError("Amounts cannot be negative")

    difference = expected_paise - actual_paise

    if actual_paise == 0 and expected_paise > 0:
        result = "missing"
    elif difference == 0:
        result = "matched"
    elif difference > 0:
        result = "short"
    else:
        result = "excess"

    return {
        "expected_paise": expected_paise,
        "actual_paise": actual_paise,
        "difference_paise": difference,
        "result": result
    }


def reconcile_transaction(
    amount,
    currency,
    exchange_rate,
    gateway_fee_paise,
    actual_settlement_paise
):
    gross_paise = convert_to_paise(
        amount,
        currency,
        exchange_rate
    )

    expected_paise = calculate_fee(
        gross_paise,
        gateway_fee_paise
    )

    result = reconcile(
        expected_paise,
        actual_settlement_paise
    )

    return {
        "original_amount": str(amount),
        "original_currency": currency.upper(),
        "exchange_rate": str(exchange_rate),
        "gross_paise": gross_paise,
        "gateway_fee_paise": gateway_fee_paise,
        **result
    }


if __name__ == "__main__":
    transaction = reconcile_transaction(
        amount=10000,
        currency="USD",
        exchange_rate="83",
        gateway_fee_paise=10000,
        actual_settlement_paise=820000
    )

    print("MULTI-CURRENCY RECONCILIATION")
    print("-" * 35)

    for key, value in transaction.items():
        print(f"{key}: {value}")
