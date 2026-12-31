import importlib.util
import unittest

spec = importlib.util.spec_from_file_location("cart", "27.DesignAnE-CommerceShoppingCartSystem.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestAddProductQuantity(unittest.TestCase):
    def setUp(self):
        self.cart = mod.ShoppingCart()
        self.laptop = mod.Product(1, "Laptop", 1200.00)

    def test_valid_quantity_is_added(self):
        self.cart.add_product(self.laptop, 2)
        self.assertEqual(self.cart.items[1].quantity, 2)

    def test_zero_quantity_is_rejected(self):
        self.cart.add_product(self.laptop, 0)
        self.assertEqual(len(self.cart.items), 0)

    def test_negative_quantity_is_rejected(self):
        self.cart.add_product(self.laptop, -2)
        self.assertEqual(len(self.cart.items), 0)

    def test_invalid_quantity_keeps_existing_cart(self):
        self.cart.add_product(self.laptop, 1)
        self.cart.add_product(self.laptop, -1)
        self.assertEqual(self.cart.items[1].quantity, 1)

    def test_valid_quantity_increases_existing_product(self):
       self.cart.add_product(self.laptop, 1)
       self.cart.add_product(self.laptop, 2)
       self.assertEqual(self.cart.items[1].quantity, 3)

if __name__ == "__main__":
    unittest.main()