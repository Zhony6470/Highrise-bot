import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from commands.set_position import handle_set_position


class FakeRoleManager:
    def __init__(self, permissions=()):
        self.permissions = set(permissions)
        self.reload_calls = 0

    def reload(self):
        self.reload_calls += 1

    def has_permission(self, user_id):
        return user_id in self.permissions


class SetPositionPermissionTests(unittest.IsolatedAsyncioTestCase):
    def make_bot(self, permissions=()):
        position = object()
        bot = SimpleNamespace(
            bot_username="Dj.Z",
            owner_id="owner",
            bot_id="dj-bot",
            role_manager=FakeRoleManager(permissions),
            position_manager_common=SimpleNamespace(
                set_current_position=AsyncMock(
                    return_value="<#66FF99>Posición del bot guardada correctamente."
                )
            ),
            get_user_position=AsyncMock(return_value=position),
            highrise=SimpleNamespace(teleport=AsyncMock()),
        )
        return bot, position

    async def test_room_owner_can_set_position(self):
        bot, position = self.make_bot()
        result = await handle_set_position(
            bot, SimpleNamespace(id="owner"), "!set @Dj.Z"
        )
        self.assertIn("guardada correctamente", result)
        bot.position_manager_common.set_current_position.assert_awaited_once_with("owner")
        bot.highrise.teleport.assert_awaited_once_with("dj-bot", position)

    async def test_advanced_permission_can_set_position(self):
        bot, _ = self.make_bot({"advanced-user"})
        result = await handle_set_position(
            bot, SimpleNamespace(id="advanced-user"), "!set @Dj.Z"
        )
        self.assertIn("guardada correctamente", result)
        bot.position_manager_common.set_current_position.assert_awaited_once_with(
            "advanced-user"
        )

    async def test_moderator_without_advanced_permission_is_denied(self):
        bot, _ = self.make_bot()
        result = await handle_set_position(
            bot, SimpleNamespace(id="moderator"), "!set @Dj.Z"
        )
        self.assertIn("permiso avanzado", result)
        bot.position_manager_common.set_current_position.assert_not_awaited()

    async def test_regular_user_is_denied(self):
        bot, _ = self.make_bot()
        result = await handle_set_position(
            bot, SimpleNamespace(id="regular-user"), "!set @Dj.Z"
        )
        self.assertIn("permiso avanzado", result)
        bot.position_manager_common.set_current_position.assert_not_awaited()

    async def test_command_for_another_bot_is_ignored(self):
        bot, _ = self.make_bot({"advanced-user"})
        result = await handle_set_position(
            bot, SimpleNamespace(id="advanced-user"), "!set @Zeta"
        )
        self.assertIsNone(result)
        bot.position_manager_common.set_current_position.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
