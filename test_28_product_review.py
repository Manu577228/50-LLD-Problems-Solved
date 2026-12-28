"""Tests for problem 28. Run: python3 -m unittest test_28_product_review"""

import importlib.util
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "product_review", Path(__file__).with_name("28.DesignAProductReviewSystem.py")
)
reviews = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reviews)


class ProductReviewTests(unittest.TestCase):
    def setUp(self):
        self.system = reviews.ReviewSystem()
        self.system.add_product(1, "Notebook")
        self.product = self.system.products[1]

    def test_rejects_invalid_ratings_on_empty_product(self):
        for rating in (-1, 0, 6, 10):
            with self.subTest(rating=rating):
                with self.assertRaises(ValueError):
                    self.system.add_review(1, "invalid", rating, "Rejected")
                self.assertEqual(self.product.get_all_reviews(), [])
                self.assertEqual(self.product.total_rating, 0)
                self.assertEqual(self.product.average_rating(), 0.0)

    def test_boundaries_and_average_survive_rejected_reviews(self):
        self.system.add_review(1, "low", 1, "Minimum")
        self.system.add_review(1, "high", 5, "Maximum")
        expected = [("low", 1, "Minimum"), ("high", 5, "Maximum")]
        self.assertEqual(self.product.get_all_reviews(), expected)
        self.assertEqual(self.product.average_rating(), 3.0)
        for rating in (-1, 0, 6, 10):
            with self.subTest(rating=rating):
                with self.assertRaises(ValueError):
                    self.product.add_review(reviews.Review("invalid", rating, "Rejected"))
                self.assertEqual(self.product.get_all_reviews(), expected)
                self.assertEqual(self.product.total_rating, 6)
                self.assertEqual(self.product.average_rating(), 3.0)

    def test_concurrent_valid_and_invalid_additions(self):
        def add(rating):
            review = reviews.Review("worker", rating, "Concurrent")
            if rating < 1 or rating > 5:
                with self.assertRaises(ValueError):
                    self.product.add_review(review)
            else:
                self.product.add_review(review)

        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(add, [1, 5, 0, 6] * 25))

        self.assertEqual(len(self.product.get_all_reviews()), 50)
        self.assertEqual(self.product.total_rating, 150)
        self.assertEqual(self.product.average_rating(), 3.0)


if __name__ == "__main__":
    unittest.main()
