"""Focused tests for multi-profile connection settings (issue #210).

Covers ``SERVER_PROFILES`` loading in ``honeybot.api.main`` and the
fallback to the ``[INFO]`` section when no profile matches. Run with:

    PYTHONPATH=src python3 -m unittest honeybot.test_server_profiles -v
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

# ``tomli`` is a declared dependency; fall back to stdlib ``tomllib``
# (Python 3.11+) so this test also runs where it is not installed yet.
try:
    import tomli  # noqa: F401
except ModuleNotFoundError:  # pragma: no cover - depends on environment
    import tomllib
    import types

    sys.modules["tomli"] = types.SimpleNamespace(load=tomllib.load)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from honeybot.api import main  # noqa: E402
from honeybot.api.main import BotCore, resolve_server_profile  # noqa: E402

INFO = {
    "server_url": "irc.libera.chat",
    "port": 6667,
    "name": "liberaBot",
    "autojoin_channels": ["#libera"],
}


def configs_with_profiles(current="example"):
    return {
        "INFO": dict(INFO),
        "SERVER_PROFILES": {
            "current": current,
            "libera": {
                "server_url": "irc.libera.chat",
                "port": 6667,
                "name": "liberaBot",
                "autojoin_channels": ["#libera"],
            },
            "example": {
                "server_url": "irc.example.com",
                "port": 6697,
                "name": "exampleBot",
                "autojoin_channels": ["#example"],
            },
        },
    }


class ResolveServerProfileTests(unittest.TestCase):
    def test_loads_current_server_profile(self):
        name, connection = resolve_server_profile(configs_with_profiles())
        self.assertEqual(name, "example")
        self.assertEqual(connection["server_url"], "irc.example.com")
        self.assertEqual(connection["port"], 6697)
        self.assertEqual(connection["name"], "exampleBot")
        self.assertEqual(connection["autojoin_channels"], ["#example"])

    def test_partial_profile_falls_back_to_info_fields(self):
        configs = configs_with_profiles(current="partial")
        configs["SERVER_PROFILES"]["partial"] = {"server_url": "irc.partial.net"}
        name, connection = resolve_server_profile(configs)
        self.assertEqual(name, "partial")
        self.assertEqual(connection["server_url"], "irc.partial.net")
        self.assertEqual(connection["port"], INFO["port"])
        self.assertEqual(connection["name"], INFO["name"])
        self.assertEqual(connection["autojoin_channels"], INFO["autojoin_channels"])

    def test_falls_back_to_info_when_no_server_profiles(self):
        name, connection = resolve_server_profile({"INFO": dict(INFO)})
        self.assertIsNone(name)
        self.assertEqual(connection, INFO)

    def test_falls_back_to_info_when_current_profile_missing(self):
        name, connection = resolve_server_profile(configs_with_profiles(current="nosuch"))
        self.assertIsNone(name)
        self.assertEqual(connection, INFO)

    def test_explicit_profile_name_overrides_current(self):
        name, connection = resolve_server_profile(configs_with_profiles(), profile_name="libera")
        self.assertEqual(name, "libera")
        self.assertEqual(connection["server_url"], "irc.libera.chat")

    def test_array_of_tables_server_profiles(self):
        configs = {
            "INFO": {**INFO, "current_profile": "example"},
            "SERVER_PROFILES": [
                {"profile_name": "libera", "server_url": "irc.libera.chat"},
                {"profile_name": "example", "server_url": "irc.example.com", "port": 6697},
            ],
        }
        name, connection = resolve_server_profile(configs)
        self.assertEqual(name, "example")
        self.assertEqual(connection["server_url"], "irc.example.com")
        self.assertEqual(connection["port"], 6697)
        self.assertEqual(connection["name"], INFO["name"])


TOML_WITH_PROFILES = """
[INFO]
server_url = "irc.libera.chat"
port = 6667
name = "liberaBot"
autojoin_channels = ["#libera"]

[SERVER_PROFILES]
current = "example"

[SERVER_PROFILES.example]
server_url = "irc.example.com"
port = 6697
name = "exampleBot"
autojoin_channels = ["#example"]

[PLUGINS]
downloaded = []

[USERNAMES]
owners = []
friends = []
"""

TOML_WITHOUT_PROFILES = """
[INFO]
server_url = "irc.libera.chat"
port = 6667
name = "liberaBot"
autojoin_channels = ["#libera"]

[PLUGINS]
downloaded = []

[USERNAMES]
owners = []
friends = []
"""


def make_bot(toml_text):
    tmp = tempfile.TemporaryDirectory()
    toml_path = Path(tmp.name) / "settings.toml"
    toml_path.write_text(toml_text)
    info = {
        "toml_path": str(toml_path),
        "settings_path": tmp.name,
        "cwd": tmp.name,
        "plugins_path": tmp.name,
    }
    with mock.patch.object(main, "get_requirements", return_value=[]):
        bot = BotCore(info)
    bot._tmpdir = tmp  # keep temp dir alive for the test
    return bot


class BotCoreServerProfilesTests(unittest.TestCase):
    def test_botcore_loads_current_server_profile_from_toml(self):
        bot = make_bot(TOML_WITH_PROFILES)
        self.addCleanup(bot._tmpdir.cleanup)
        self.addCleanup(bot.irc.close)
        self.assertEqual(bot.server_profile, "example")
        self.assertEqual(bot.server_url, "irc.example.com")
        self.assertEqual(bot.port, 6697)
        self.assertEqual(bot.name, "exampleBot")
        self.assertEqual(bot.autojoin_channels, ["#example"])

    def test_botcore_falls_back_to_info_without_server_profiles(self):
        bot = make_bot(TOML_WITHOUT_PROFILES)
        self.addCleanup(bot._tmpdir.cleanup)
        self.addCleanup(bot.irc.close)
        self.assertIsNone(bot.server_profile)
        self.assertEqual(bot.server_url, "irc.libera.chat")
        self.assertEqual(bot.port, 6667)
        self.assertEqual(bot.name, "liberaBot")
        self.assertEqual(bot.autojoin_channels, ["#libera"])

    def test_shipped_settings_toml_defines_current_profile(self):
        settings = Path(__file__).resolve().parent / "settings" / "settings.toml"
        with open(settings, "rb") as f:
            configs = main.tomli.load(f)
        self.assertIn("SERVER_PROFILES", configs)
        current = configs["SERVER_PROFILES"]["current"]
        name, connection = resolve_server_profile(configs)
        self.assertEqual(name, current)
        self.assertEqual(connection["server_url"], configs["INFO"]["server_url"])


if __name__ == "__main__":
    unittest.main()
