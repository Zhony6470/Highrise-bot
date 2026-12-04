import asyncio
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from bots.ghost_wave import main as ghost_main


class GlobalIntervalTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "globinslayer.json"
        self.data_patch = patch.object(ghost_main, "DATA", self.data_file)
        self.data_patch.start()

    def tearDown(self):
        self.data_patch.stop()
        self.temp_dir.cleanup()

    def test_store_migrates_legacy_interval_and_preserves_access_data(self):
        self.data_file.write_text(
            json.dumps(
                {
                    "interval": 90,
                    "rooms": {
                        "SalaA": {"interval": 45, "link": "https://example.com/a"},
                        "SalaB": {"interval": 60, "link": "https://example.com/b"},
                    },
                    "admins": ["admin-id"],
                    "subs": ["subscriber-id"],
                    "conversations": {"subscriber-id": "conversation-id"},
                    "names": {"subscriber-id": "Player"},
                }
            ),
            encoding="utf8",
        )

        store = ghost_main.Store()

        self.assertEqual(store.d["global_interval"], 90)
        self.assertNotIn("interval", store.d)
        self.assertNotIn("interval", store.d["rooms"]["SalaA"])
        self.assertNotIn("interval", store.d["rooms"]["SalaB"])
        self.assertEqual(store.d["admins"], ["admin-id"])
        self.assertEqual(store.d["subs"], ["subscriber-id"])
        self.assertEqual(store.d["conversations"]["subscriber-id"], "conversation-id")
        self.assertEqual(store.d["names"]["subscriber-id"], "Player")
        self.assertEqual(store.d["rooms"]["SalaA"]["link"], "https://example.com/a")

    def test_room_specific_intervals_do_not_override_global_default(self):
        self.data_file.write_text(
            json.dumps(
                {
                    "rooms": {
                        "SalaA": {"interval": 45},
                        "SalaB": {"interval": 120},
                    }
                }
            ),
            encoding="utf8",
        )

        store = ghost_main.Store()

        self.assertEqual(store.d["global_interval"], 75)
        self.assertNotIn("interval", store.d["rooms"]["SalaA"])
        self.assertNotIn("interval", store.d["rooms"]["SalaB"])

    def test_default_interval_remains_75_minutes(self):
        store = ghost_main.Store()
        self.assertEqual(store.d["global_interval"], 75)

    def test_interval_command_updates_all_active_rooms_globally(self):
        bot = ghost_main.Bot()
        bot.owner_id = "owner"
        bot.now = lambda: datetime(2026, 12, 4, 9, 10, tzinfo=timezone.utc)
        bot.store.d["global_interval"] = 75
        bot.store.d["rooms"] = {
            "SalaA": {
                "enabled": True,
                "waiting": False,
                "last": "2026-12-04T09:00:00+00:00",
                "next": "2026-12-04T10:15:00+00:00",
                "alerted": True,
            },
            "SalaB": {
                "enabled": True,
                "waiting": False,
                "last": "2026-12-04T08:30:00+00:00",
                "next": "2026-12-04T09:45:00+00:00",
                "alerted": True,
            },
            "SalaEnEspera": {
                "enabled": True,
                "waiting": True,
                "last": "2026-12-04T07:00:00+00:00",
                "next": "2026-12-04T08:15:00+00:00",
                "alerted": True,
            },
        }
        bot.store.save = lambda: None

        response = asyncio.run(bot.command("owner", "!globin intervalo 45"))

        self.assertEqual(bot.store.d["global_interval"], 45)
        self.assertEqual(bot.store.d["rooms"]["SalaA"]["next"], "2026-12-04T09:45:00+00:00")
        self.assertEqual(bot.store.d["rooms"]["SalaB"]["next"], "2026-12-04T09:15:00+00:00")
        self.assertEqual(bot.store.d["rooms"]["SalaEnEspera"]["next"], "2026-12-04T08:15:00+00:00")
        self.assertTrue(bot.store.d["rooms"]["SalaEnEspera"]["alerted"])
        self.assertFalse(bot.store.d["rooms"]["SalaA"]["alerted"])
        self.assertIn("45 minutos", response)
        self.assertIn("2 horarios activos", response)

    def test_interval_command_without_value_reports_current_global_value(self):
        bot = ghost_main.Bot()
        bot.owner_id = "owner"
        bot.store.d["global_interval"] = 60

        response = asyncio.run(bot.command("owner", "!globin intervalo"))

        self.assertIn("60 minutos", response)


if __name__ == "__main__":
    unittest.main()
