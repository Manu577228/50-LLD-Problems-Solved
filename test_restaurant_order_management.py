import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location(
    "restaurant",
    pathlib.Path(__file__).with_name("15.DesignRestaurantOrderManagement.py"),
)
restaurant = importlib.util.module_from_spec(spec)
spec.loader.exec_module(restaurant)

class TestRestaurantValidation(unittest.TestCase):
    def setUp(self):
        self.r = restaurant.Restaurant()
        self.r.add_menu_item(1, "Margherita Pizza", 250)
        self.r.add_menu_item(3, "Cold Coffee", 90)

    def test_unknown_item_id_raises_and_order_not_stored(self):
        with self.assertRaises(ValueError):
            self.r.place_order(103, [999])
        self.assertNotIn(103, self.r.orders)

    def test_mixed_known_and_unknown_ids_raise(self):
        with self.assertRaises(ValueError):
            self.r.place_order(103, [1, 999])
        self.assertNotIn(103, self.r.orders)

    def test_empty_item_ids_raise(self):
        with self.assertRaises(ValueError):
            self.r.place_order(103, [])
        self.assertNotIn(103, self.r.orders)

    def test_rejected_order_does_not_overwrite_existing(self):
        self.r.place_order(101, [1])
        with self.assertRaises(ValueError):
            self.r.place_order(101, [999])
        self.assertEqual(self.r.orders[101].total, 250)

    def test_negative_price_raises_and_menu_unchanged(self):
        with self.assertRaises(ValueError):
            self.r.add_menu_item(2, "Pasta Alfredo", -100)
        self.assertNotIn(2, self.r.menu_items)

    def test_negative_price_does_not_overwrite_existing_item(self):
        with self.assertRaises(ValueError):
            self.r.add_menu_item(1, "Margherita Pizza", -1)
        self.assertEqual(self.r.menu_items[1].price, 250)

    def test_zero_price_is_valid(self):
        self.r.add_menu_item(4, "Water", 0)
        order = self.r.place_order(104, [4])
        self.assertEqual(order.total, 0)

    def test_valid_order_total_unchanged(self):
        order = self.r.place_order(101, [1, 3])
        self.assertEqual(order.total, 340)
        self.assertEqual(order.status, "Pending")

    def test_generator_of_valid_ids(self):
        order = self.r.place_order(105, (i for i in [1, 3]))
        self.assertEqual([item.id for item in order.items], [1, 3])
        self.assertEqual(order.total, 340)

    def test_empty_generator_raises(self):
        with self.assertRaises(ValueError):
            self.r.place_order(105, (i for i in []))
        self.assertNotIn(105, self.r.orders)

    def test_generator_with_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            self.r.place_order(105, (i for i in [1, 999]))
        self.assertNotIn(105, self.r.orders)

    def test_other_iterables_still_work(self):
        order = self.r.place_order(106, (1, 3))
        self.assertEqual(order.total, 340)

if __name__ == "__main__":
    unittest.main()