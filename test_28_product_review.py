"""Tests for 28.DesignAProductReviewSystem.py. Run: python test_28_product_review.py"""

import importlib.util
import unittest
from pathlib import Path

# The file name starts with a number and contains a dot, so load it by path
_path = Path(__file__).with_name("28.DesignAProductReviewSystem.py")
_spec = importlib.util.spec_from_file_location("product_review", _path)
pr_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pr_module)

Review = pr_module.Review
Product = pr_module.Product
ReviewSystem = pr_module.ReviewSystem


class ProductReviewSystemTests(unittest.TestCase):
    def setUp(self):
        self.system = ReviewSystem()
        self.system.add_product(1, "Test Product")

    def test_valid_ratings_boundary_values(self):
        """Test that boundary ratings 1 and 5 are accepted."""
        # Rating 1 should work
        self.system.add_review(1, "User1", 1, "Poor")
        # Rating 5 should work
        self.system.add_review(1, "User2", 5, "Excellent")
        self.assertEqual(len(self.system.products[1].reviews), 2)

    def test_valid_ratings_middle_values(self):
        """Test that middle ratings 2, 3, 4 are accepted."""
        for rating in [2, 3, 4]:
            self.system.add_review(1, f"User{rating}", rating, "OK")
        self.assertEqual(len(self.system.products[1].reviews), 3)

    def test_invalid_rating_zero_raises_error(self):
        """Test that rating 0 raises ValueError."""
        with self.assertRaises(ValueError) as ctx:
            self.system.add_review(1, "User", 0, "Invalid")
        self.assertIn("1 and 5", str(ctx.exception))

    def test_invalid_rating_negative_raises_error(self):
        """Test that negative rating raises ValueError."""
        with self.assertRaises(ValueError) as ctx:
            self.system.add_review(1, "User", -1, "Invalid")
        self.assertIn("1 and 5", str(ctx.exception))

    def test_invalid_rating_above_five_raises_error(self):
        """Test that rating > 5 raises ValueError."""
        with self.assertRaises(ValueError) as ctx:
            self.system.add_review(1, "User", 10, "Invalid")
        self.assertIn("1 and 5", str(ctx.exception))

    def test_invalid_rating_float_raises_error(self):
        """Test that float rating raises ValueError."""
        with self.assertRaises(ValueError) as ctx:
            self.system.add_review(1, "User", 3.5, "Invalid")
        self.assertIn("1 and 5", str(ctx.exception))

    def test_invalid_rating_string_raises_error(self):
        """Test that string rating raises ValueError."""
        with self.assertRaises(ValueError):
            self.system.add_review(1, "User", "five", "Invalid")

    def test_invalid_rating_none_raises_error(self):
        """Test that None rating raises ValueError."""
        with self.assertRaises(ValueError):
            self.system.add_review(1, "User", None, "Invalid")

    def test_average_rating_calculates_correctly(self):
        """Test average rating calculation with valid ratings."""
        self.system.add_review(1, "A", 1, "Poor")
        self.system.add_review(1, "B", 5, "Excellent")
        self.system.add_review(1, "C", 3, "Average")
        # Average of 1, 5, 3 = 3.0
        self.assertEqual(self.system.products[1].average_rating(), 3.0)

    def test_invalid_rating_does_not_corrupt_reviews(self):
        """Test that invalid rating doesn't add a review."""
        initial_count = len(self.system.products[1].reviews)
        try:
            self.system.add_review(1, "User", 10, "Invalid")
        except ValueError:
            pass
        # Review count should be unchanged
        self.assertEqual(len(self.system.products[1].reviews), initial_count)


# Java tests - we'll run the Java file separately
# This test file is for Python only


if __name__ == "__main__":
    unittest.main()