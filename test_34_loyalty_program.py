"""Regression tests for 34.DesignaLoyaltyProgram.py."""

import importlib.util
import unittest
from pathlib import Path

_py_path = Path(__file__).with_name("34.DesignaLoyaltyProgram.py")
_spec = importlib.util.spec_from_file_location("loyalty_program", _py_path)
loyalty_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(loyalty_module)


class LoyaltyProgramTests(unittest.TestCase):
    def setUp(self):
        self.service = loyalty_module.LoyaltyService()
        self.service.enroll_user("U1", "Test User")
        self.service.earn_points("U1", 150)

    def test_zero_and_negative_redemptions_preserve_state(self):
        original_balance = self.service.get_user_points("U1")
        original_transactions = self.service.transactions.copy()

        for points in (0, -10):
            with self.subTest(points=points):
                with self.assertRaises(ValueError):
                    self.service.redeem_points("U1", points)
                self.assertEqual(self.service.get_user_points("U1"), original_balance)
                self.assertEqual(self.service.transactions, original_transactions)

    def test_valid_redemption_deducts_points_and_records_transaction(self):
        self.assertTrue(self.service.redeem_points("U1", 10))

        self.assertEqual(self.service.get_user_points("U1"), 5)
        self.assertEqual(len(self.service.transactions), 2)
        self.assertEqual(self.service.transactions[-1][:3], ("redeem", "U1", 10))

    def test_insufficient_balance_preserves_state(self):
        original_balance = self.service.get_user_points("U1")
        original_transactions = self.service.transactions.copy()

        self.assertFalse(self.service.redeem_points("U1", 20))

        self.assertEqual(self.service.get_user_points("U1"), original_balance)
        self.assertEqual(self.service.transactions, original_transactions)


if __name__ == "__main__":
    unittest.main()
