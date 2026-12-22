"""
[nano.py]
Nano (XNO) Price Checking Plugin

[About]
Checks the current price of Nano (XNO) through the keyless CoinGecko API

[Commands]
>>> .xno [currency]
returns the current value of one Nano (XNO) in the currency specified (default is USD).
>>> .nano [currency]
same as .xno
Currency is a code such as USD, EUR, GBP or BTC.
"""

import requests

API_URL = "https://api.coingecko.com/api/v3/simple/price"
COIN_ID = "nano"
COMMANDS = (".xno", ".nano")


def price_message(data, currency):
    """Return the reply for a CoinGecko simple/price answer, or None if it has no price."""
    price = data.get(COIN_ID, {}).get(currency.lower())
    if price is None:
        return None
    return f"Nano (XNO): {price} {currency.upper()}"


class Plugin:
    def __init__(self):
        pass

    def run(self, incoming, methods, info, bot_info):
        try:
            msgs = info["args"][1:][0].split()
            if info["command"] == "PRIVMSG" and msgs and msgs[0].lower() in COMMANDS:
                currency = msgs[1] if len(msgs) > 1 else "USD"
                if not currency.isalnum() or len(currency) > 10:
                    methods["send"](info["address"], "Usage: .xno [currency], e.g. .xno EUR")
                    return

                params = {"ids": COIN_ID, "vs_currencies": currency.lower()}
                result = requests.get(API_URL, params=params, timeout=10)
                message = price_message(result.json(), currency)
                if message is None:
                    message = f"No Nano (XNO) price in {currency.upper()}"
                methods["send"](info["address"], message)

        except Exception as e:
            print("woops! nano plugin error:", e)
