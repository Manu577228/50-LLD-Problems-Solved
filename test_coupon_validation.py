"""Tests for Coupon validation fixes."""

import unittest
import importlib.util
import sys
from pathlib import Path

# Load the module by path
_path = Path(__file__).with_name("31.DesignACouponORDiscountManagerSystem.py")
_spec = importlib.util.spec_from_file_location("coupon", _path)
cm_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cm_module)

CouponManager = cm_module.CouponManager
PercentageDiscount = cm_module.PercentageDiscount
FlatDiscount = cm_module.FlatDiscount


class CouponValidationTests(unittest.TestCase):
    def setUp(self):
        self.mgr = CouponManager.instance()
        # Clear any existing coupons
        self.mgr.coupons.clear()

    def test_create_coupon_valid_percent(self):
        """Test creating valid percent coupon."""
        self.mgr.create_coupon("DISC10", "percent", 10, 3, 100, 5)
        self.assertIn("DISC10", self.mgr.coupons)

    def test_create_coupon_valid_flat(self):
        """Test creating valid flat coupon."""
        self.mgr.create_coupon("FLAT50", "flat", 50, 5, 200, 2)
        self.assertIn("FLAT50", self.mgr.coupons)

    def test_create_coupon_invalid_type_raises_error(self):
        """Test that invalid coupon type raises ValueError."""
        with self.assertRaises(ValueError) as ctx:
            self.mgr.create_coupon("BAD", "percentage", 20, 3, 100, 5)
        self.assertIn("percent", str(ctx.exception).lower())

    def test_create_coupon_invalid_type_flat_typo(self):
        """Test that typo'd type like 'percentage' raises error."""
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("SAVE20", "percentage", 20, 3, 100, 5)

    def test_create_coupon_percent_over_100_raises_error(self):
        """Test that percent > 100 raises ValueError."""
        with self.assertRaises(ValueError) as ctx:
            self.mgr.create_coupon("PCT150", "percent", 150, 3, 100, 5)
        self.assertIn("100", str(ctx.exception))

    def test_create_coupon_percent_negative_raises_error(self):
        """Test that negative percent raises ValueError."""
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("NEG", "percent", -20, 3, 100, 5)

    def test_create_coupon_flat_negative_raises_error(self):
        """Test that negative flat amount raises ValueError."""
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("NEG", "flat", -50, 3, 100, 5)

    def test_create_coupon_boundary_percent_zero(self):
        """Test percent 0 is valid."""
        self.mgr.create_coupon("ZERO", "percent", 0, 3, 100, 5)
        self.assertIn("ZERO", self.mgr.coupons)

    def test_create_coupon_boundary_percent_100(self):
        """Test percent 100 is valid."""
        self.mgr.create_coupon("HUNDRED", "percent", 100, 3, 100, 5)
        self.assertIn("HUNDRED", self.mgr.coupons)

    def test_create_coupon_invalid_does_not_add_to_collection(self):
        """Test that failed coupon creation doesn't modify collection."""
        initial_count = len(self.mgr.coupons)
        try:
            self.mgr.create_coupon("BAD", "percentage", 20, 3, 100, 5)
        except ValueError:
            pass
        self.assertEqual(len(self.mgr.coupons), initial_count)

    def test_percentage_discount_clamps_at_zero(self):
        """Test that percentage discount clamps at 0 (no negative total)."""
        # 150% discount on 200 should give 0, not -100
        disc = PercentageDiscount(150)
        result = disc.apply(200)
        self.assertEqual(result, 0)

    def test_percentage_discount_100_percent_gives_zero(self):
        """Test that 100% discount gives 0."""
        disc = PercentageDiscount(100)
        result = disc.apply(200)
        self.assertEqual(result, 0)

    def test_flat_discount_clamps_at_zero(self):
        """Test that flat discount clamps at 0."""
        disc = FlatDiscount(500)
        result = disc.apply(200)
        self.assertEqual(result, 0)

    def test_apply_coupon_with_150_percent_clamps_at_zero(self):
        """Test that 150% coupon is rejected at creation time."""
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("PCT150", "percent", 150, 3, 100, 5)

    def test_apply_coupon_with_negative_flat_rejected(self):
        """Test that negative flat coupon creation is rejected."""
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("NEG", "flat", -50, 3, 100, 5)

    def test_apply_coupon_with_negative_percent_rejected(self):
        """Test that negative percent coupon creation is rejected."""
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("NEG", "percent", -20, 3, 100, 5)


if __name__ == "__main__":
    unittest.main()
