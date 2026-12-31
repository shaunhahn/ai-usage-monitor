from datetime import date

# US dollars per million tokens: (input, output). Listed newest first by start date.
PRICES = {
    "gemini-3.5-flash-lite": [(date.min, 0.30, 2.50)],
    "gemini-3.8-flash": [(date(2027, 1, 1), 1.50, 7.50), (date.min, 0.75, 3.75)],
}

MODELS = list(PRICES)


def estimate_cost(model, input_tokens, output_tokens, on=None):
    """Cost at paid rates. Requests on the free tier are not actually billed."""
    on = on or date.today()
    for start, input_price, output_price in PRICES[model]:
        if on >= start:
            return (input_tokens * input_price + output_tokens * output_price) / 1_000_000