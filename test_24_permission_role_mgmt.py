"""Tests for 24.DesignPermissionandRoleManagementSystem.py. Run: py -m unittest test_24_permission_role_mgmt.py"""


import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("24.DesignPermissionandRoleManagementSystem.py")
spec = importlib.util.spec_from_file_location("perm_sys", MODULE_PATH)
if spec is None or spec.loader is None:
    raise ImportError(f"Could not load spec for {MODULE_PATH}")

perm_sys = importlib.util.module_from_spec(spec)
spec.loader.exec_module(perm_sys)


class PermissionSystemTests(unittest.TestCase):
    def setUp(self):
        self.system = perm_sys.PermissionSystem()

    def test_multi_role_permission_granted_by_later_role(self):
        # Viewer lacks 'delete'; Admin grants it. All roles must be checked.
        self.system.add_role("viewer")
        self.system.add_role("admin")
        self.system.add_permission_to_role("admin", "delete")
        self.system.add_user("alice")
        self.system.assign_role_to_user("alice", "viewer")
        self.system.assign_role_to_user("alice", "admin")

        self.assertTrue(self.system.check_user_permission("alice", "delete"))

    def test_negative_permission_check(self):
        self.system.add_role("viewer")
        self.system.add_user("bob")
        self.system.assign_role_to_user("bob", "viewer")

        self.assertFalse(self.system.check_user_permission("bob", "delete"))
        self.assertFalse(self.system.check_user_permission("bob", "super_sudo"))


if __name__ == "__main__":
    unittest.main()
