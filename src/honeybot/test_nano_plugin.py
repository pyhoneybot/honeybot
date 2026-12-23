"""Tests for the Nano (XNO) price plugin. Run with:

    PYTHONPATH=src python3 -m unittest honeybot.test_nano_plugin -v
"""

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from honeybot.plugins.downloaded.nano import main as nano  # noqa: E402


def message(text):
    return {"command": "PRIVMSG", "address": "#chan", "args": ["#chan", text]}


def run(text, data):
    sent = []
    methods = {"send": lambda address, msg: sent.append((address, msg))}
    response = mock.Mock()
    response.json.return_value = data
    with mock.patch.object(nano.requests, "get", return_value=response) as get:
        nano.Plugin().run(None, methods, message(text), {})
    return sent, get


class NanoPluginTests(unittest.TestCase):
    def test_default_currency_is_usd(self):
        sent, get = run(".xno", {"nano": {"usd": 0.85}})
        self.assertEqual(sent, [("#chan", "Nano (XNO): 0.85 USD")])
        self.assertEqual(get.call_args.kwargs["params"], {"ids": "nano", "vs_currencies": "usd"})

    def test_other_currency_and_alias(self):
        sent, get = run(".nano eur", {"nano": {"eur": 0.79}})
        self.assertEqual(sent, [("#chan", "Nano (XNO): 0.79 EUR")])
        self.assertEqual(get.call_args.kwargs["params"]["vs_currencies"], "eur")

    def test_unknown_currency(self):
        sent, _ = run(".xno ZZZ", {"nano": {}})
        self.assertEqual(sent, [("#chan", "No Nano (XNO) price in ZZZ")])

    def test_rejects_odd_currency_without_a_request(self):
        sent, get = run(".xno us$d", {})
        self.assertEqual(sent, [("#chan", "Usage: .xno [currency], e.g. .xno EUR")])
        get.assert_not_called()

    def test_ignores_other_messages(self):
        sent, get = run("hello .xno", {})
        self.assertEqual(sent, [])
        get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
