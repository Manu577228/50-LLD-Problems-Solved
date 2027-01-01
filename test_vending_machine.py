"""Tests for Vending Machine fixes."""

import unittest
import importlib.util
import sys
from pathlib import Path

# Load the module by path
_path = Path(__file__).with_name("07.DesignAVendingMachine.py")
_spec = importlib.util.spec_from_file_location("vending", _path)
vm_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vm_module)

VendingMachine = vm_module.VendingMachine
Product = vm_module.Product
Inventory = vm_module.Inventory
CashBox = vm_module.CashBox

class VendingMachineTests(unittest.TestCase):
    def test_inventory_add_product_does_not_double_count(self):
        """Test that add_product doesn't double count quantity."""
        inv = Inventory()
        # Add product first time
        inv.add_product(Product("A1", "Water", 300, 10))
        self.assertEqual(inv.get_product("A1").qty, 10)
        
        # Add same product again - should add to existing qty, not double
        inv.add_product(Product("A1", "Water", 300, 5))
        self.assertEqual(inv.get_product("A1").qty, 15, "Qty should be 10 + 5 = 15, not 20")

    def test_vending_machine_seed_demo_correct_quantities(self):
        """Test that seed_demo initializes correct quantities (not double)."""
        vm = VendingMachine()
        # A1 should be 10, not 20
        product = vm.inventory.get_product("A1")
        self.assertEqual(product.qty, 10, f"A1 qty should be 10, got {product.qty}")
        
        product = vm.inventory.get_product("A2")
        self.assertEqual(product.qty, 5, f"A2 qty should be 5, got {product.qty}")
        
        product = vm.inventory.get_product("B1")
        self.assertEqual(product.qty, 7, f"B1 qty should be 7, got {product.qty}")

    def test_purchase_fails_without_change_does_not_keep_payment(self):
        """Test that failed purchase (no change) doesn't keep payment in cashbox."""
        # Create a vending machine with limited coins that can't make certain change
        vm = VendingMachine()
        # Replace cashbox with one that has very limited coins
        # Only has 100 and 500 coins - can't make change for 500-150=350
        vm.cashbox = CashBox([500, 100])
        vm.cashbox.add_coins(500, 1)  # One 500 coin
        vm.cashbox.add_coins(100, 0)  # No 100 coins
        
        # Initial coins
        initial_total = vm.cashbox.total_cents()
        
        # B1 costs 150, pay with 500 (needs 350 change)
        # Can't make 350 with only 500 and 100 coins (no 100 coins available)
        payment = {500: 1}  # ₹5.00
        
        ok, result = vm.purchase("B1", payment)
        self.assertFalse(ok, "Purchase should fail - insufficient change")
        self.assertEqual(result, "Cannot provide change.")
        
        # Cashbox total should be unchanged (payment not accepted)
        self.assertEqual(vm.cashbox.total_cents(), initial_total, 
                        "Cashbox should not keep payment when change fails")

    def test_purchase_succeeds_with_valid_change(self):
        """Test successful purchase with valid change."""
        vm = VendingMachine()
        # A1 costs 300, pay with 500 (needs 200 change)
        payment = {500: 1}
        
        ok, result = vm.purchase("A1", payment)
        self.assertTrue(ok, "Purchase should succeed")
        self.assertEqual(result["product"], "Water Bottle")
        
        # Change should be 200 (two 100 coins)
        self.assertEqual(result["change_map"].get(100, 0), 2)
        
        # Product qty should decrease
        self.assertEqual(vm.inventory.get_product("A1").qty, 9)

    def test_purchase_insufficient_money(self):
        vm = VendingMachine()
        payment = {100: 1}  # Only ₹1.00, need ₹3.00
        ok, result = vm.purchase("A1", payment)
        self.assertFalse(ok)
        self.assertEqual(result, "Insufficient money.")

    def test_purchase_out_of_stock(self):
        vm = VendingMachine()
        # Buy all 10 A1 items
        for _ in range(10):
            vm.purchase("A1", {500: 1})
        
        # 11th should fail
        ok, result = vm.purchase("A1", {500: 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Out of Stock.")

if __name__ == "__main__":
    unittest.main()
