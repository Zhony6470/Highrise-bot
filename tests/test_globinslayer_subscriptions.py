import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bots.ghost_wave import main as globin_main



def _async_find_user(users):
    async def find_user(username):
        return users.get(username.lstrip("@"))
    return find_user


class SelfServiceSubscriptionTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "globinslayer.json"
        self.data_patch = patch.object(globin_main, "DATA", self.data_file)
        self.data_patch.start()

    def tearDown(self):
        self.data_patch.stop()
        self.temp_dir.cleanup()

    def test_user_can_subscribe_without_admin_permission(self):
        bot = globin_main.Bot()
        bot.owner_id = "owner"

        response = asyncio.run(bot.command("player-1", "!sub"))

        self.assertIn("suscrito", response.lower())
        self.assertIn("player-1", bot.store.d["subs"])
        self.assertTrue(self.data_file.exists())

    def test_subscribe_is_idempotent(self):
        bot = globin_main.Bot()
        bot.owner_id = "owner"
        bot.store.d["subs"] = ["player-1"]

        response = asyncio.run(bot.command("player-1", "!sub"))

        self.assertIn("ya estás suscrito", response.lower())
        self.assertEqual(bot.store.d["subs"].count("player-1"), 1)

    def test_user_can_unsubscribe_without_admin_permission(self):
        bot = globin_main.Bot()
        bot.owner_id = "owner"
        bot.store.d["subs"] = ["owner", "player-1"]

        response = asyncio.run(bot.command("player-1", "!unsub"))

        self.assertIn("desuscrito", response.lower())
        self.assertNotIn("player-1", bot.store.d["subs"])
        self.assertIn("owner", bot.store.d["subs"])
        self.assertTrue(self.data_file.exists())

    def test_unsubscribe_when_not_subscribed_is_safe(self):
        bot = globin_main.Bot()
        bot.owner_id = "owner"

        response = asyncio.run(bot.command("player-1", "!unsub"))

        self.assertIn("no estás suscrito", response.lower())
        self.assertNotIn("player-1", bot.store.d["subs"])


    def test_owner_can_unsubscribe_another_user_with_globin_unsub(self):
        bot = globin_main.Bot()
        bot.owner_id = "owner"
        bot.store.d["subs"] = ["owner", "player-1"]
        bot.store.d["names"]["player-1"] = "PlayerOne"
        bot.find_user = _async_find_user({"PlayerOne": ("player-1", "PlayerOne")})

        response = asyncio.run(bot.command("owner", "!globin unsub @PlayerOne"))

        self.assertIn("ya no recibirá anuncios", response)
        self.assertNotIn("player-1", bot.store.d["subs"])
        self.assertIn("owner", bot.store.d["subs"])

    def test_non_owner_cannot_unsubscribe_another_user(self):
        bot = globin_main.Bot()
        bot.owner_id = "owner"
        bot.store.d["subs"] = ["owner", "player-1"]
        bot.find_user = _async_find_user({"PlayerOne": ("player-1", "PlayerOne")})

        response = asyncio.run(bot.command("admin", "!globin unsub @PlayerOne"))

        self.assertIn("solo el propietario", response.lower())
        self.assertIn("player-1", bot.store.d["subs"])



if __name__ == "__main__":
    unittest.main()
