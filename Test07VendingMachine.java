import java.io.PrintWriter;
import java.io.StringWriter;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class Test07VendingMachine {

    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError("Test failed: " + message);
        }
    }

    private static String captureList(VendingMachine vm) {
        StringWriter sw = new StringWriter();
        PrintWriter out = new PrintWriter(sw, true);
        vm.listProducts(out);
        return sw.toString();
    }

    private static String runPurchase(VendingMachine vm, String code, Map<Integer, Integer> payment) {
        StringWriter sw = new StringWriter();
        PrintWriter out = new PrintWriter(sw, true);
        vm.purchase(code, payment, out);
        return sw.toString();
    }

    private static String runRestock(VendingMachine vm, String code, int qty) {
        StringWriter sw = new StringWriter();
        PrintWriter out = new PrintWriter(sw, true);
        vm.restock(code, qty, out);
        return sw.toString();
    }

    private static void testInitialInventory() {
        VendingMachine vm = new VendingMachine();
        String listing = captureList(vm);
        check(listing.contains("A1: Water Bottle - ₹3.0 (10 left)"), "A1 should start with 10, got:\n" + listing);
        check(listing.contains("A2: Soda Can - ₹4.5 (5 left)"), "A2 should start with 5, got:\n" + listing);
        check(listing.contains("B1: Chips - ₹1.5 (7 left)"), "B1 should start with 7, got:\n" + listing);

        Inventory inv = new Inventory();
        inv.addProduct(new Product("C1", "Gum", 100, 4));
        check(inv.getProduct("C1").qty == 4, "New product qty should be 4, not doubled");
    }

    private static void testRestocking() {
        Inventory inv = new Inventory();
        inv.addProduct(new Product("C1", "Gum", 100, 4));
        inv.addProduct(new Product("C1", "Gum", 100, 3));
        check(inv.getProduct("C1").qty == 7, "Restocking via addProduct should yield 7");

        VendingMachine vm = new VendingMachine();
        String out = runRestock(vm, "A1", 5);
        check(out.contains("Restocked A1. New qty: 15"), "A1 should restock to 15, got: " + out);
        check(captureList(vm).contains("A1: Water Bottle - ₹3.0 (15 left)"), "Listing should reflect A1=15");

        String missing = runRestock(vm, "ZZ", 5);
        check(missing.contains("Product not found."), "Unknown product restock should report not found");
    }

    private static void testSuccessfulPurchases() {
        VendingMachine vm = new VendingMachine();

        // Exact payment: B1 costs 150p
        String exactOut = runPurchase(vm, "B1", Map.of(100, 1, 50, 1));
        check(exactOut.contains("Dispensed: Chips"), "Should dispense Chips, got: " + exactOut);
        check(exactOut.contains("No change."), "Exact payment should return no change, got: " + exactOut);
        check(captureList(vm).contains("B1: Chips - ₹1.5 (6 left)"), "B1 qty should decrement to 6");

        // Overpayment: A1 costs 300p, pay 500p -> 200p change (100p x 2)
        String overOut = runPurchase(vm, "A1", Map.of(500, 1));
        check(overOut.contains("Dispensed: Water Bottle"), "Should dispense Water Bottle, got: " + overOut);
        check(overOut.contains("100p x 2"), "Should return 100p x 2 change, got: " + overOut);
        check(captureList(vm).contains("A1: Water Bottle - ₹3.0 (9 left)"), "A1 qty should decrement to 9");
    }

    private static void testFailedTransactionsDoNotModifyState() {
        VendingMachine vm = new VendingMachine();

        // 1. Insufficient funds
        String lowFunds = runPurchase(vm, "A2", Map.of(100, 2));
        check(lowFunds.contains("FAILED: Insufficient money"), "Should fail on insufficient funds");
        check(captureList(vm).contains("A2: Soda Can - ₹4.5 (5 left)"), "A2 qty must remain 5");

        // 2. Unable to make change (seedDemo has 5800p total; paying 10000p for B1=150p needs 9850p change)
        String noChange = runPurchase(vm, "B1", Map.of(10000, 1));
        check(noChange.contains("FAILED: Cannot provide change"), "Should fail when change cannot be made");
        check(captureList(vm).contains("B1: Chips - ₹1.5 (7 left)"), "B1 qty must remain 7");

        // Verify CashBox did not retain the 10000p note (a 20000p payment for B1 still cannot get 19850p change)
        String stillNoChange = runPurchase(vm, "B1", Map.of(10000, 2));
        check(stillNoChange.contains("FAILED: Cannot provide change"),
                "CashBox must not retain payment from failed transaction");

        // 3. Out of stock
        for (int i = 0; i < 5; i++) {
            String ok = runPurchase(vm, "A2", Map.of(500, 1));
            check(ok.contains("Dispensed: Soda Can"), "Purchase #" + (i + 1) + " of A2 should succeed");
        }
        String oos = runPurchase(vm, "A2", Map.of(500, 1));
        check(oos.contains("FAILED: Out of stock."), "6th purchase of A2 should fail as out of stock");

        // Direct CashBox rollback check
        CashBox cb = new CashBox(List.of(100, 50));
        cb.addCoins(100, 1);
        int before = cb.totalPaise();
        boolean changed = cb.makeChange(150, new LinkedHashMap<>());
        check(!changed && cb.totalPaise() == before, "Failed makeChange must leave CashBox untouched");
    }

    public static void main(String[] args) {
        testInitialInventory();
        testRestocking();
        testSuccessfulPurchases();
        testFailedTransactionsDoNotModifyState();
        System.out.println("All VendingMachine tests passed!");
    }
}
