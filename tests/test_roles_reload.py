import json
import tempfile
import unittest
from pathlib import Path

from services.roles import RoleManager


class RoleManagerReloadTests(unittest.TestCase):
    def test_reload_reflects_granted_and_revoked_advanced_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            roles_file = Path(directory) / "roles.json"
            roles_file.write_text(
                json.dumps({"permissions": {"advanced-user": {"username": "advanced"}}}),
                encoding="utf-8",
            )
            manager = RoleManager(str(roles_file))
            self.assertTrue(manager.has_permission("advanced-user"))

            roles_file.write_text(json.dumps({"permissions": {}}), encoding="utf-8")
            manager.reload()

            self.assertFalse(manager.has_permission("advanced-user"))


if __name__ == "__main__":
    unittest.main()
