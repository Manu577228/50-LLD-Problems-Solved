import java.util.Arrays;
import java.util.List;
import java.util.ArrayList;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

/** Standalone regression tests for problem 28 (no external dependencies).
 * Copy 28.DesignAProductReviewSystem.java to ProductReviewSystem.java in a
 * temporary directory and compile it with this class, then run this class.
 */
public class ProductReviewSystemTest {
    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }

    private static void reject(Runnable action) {
        try {
            action.run();
        } catch (IllegalArgumentException expected) {
            return;
        }
        throw new AssertionError("Expected invalid rating to be rejected");
    }

    private static void testInvalidAndBoundaryRatings() {
        ReviewSystem system = new ReviewSystem();
        system.addProduct(1, "Notebook");
        Product product = system.products.get(1);

        for (int rating : new int[]{-1, 0, 6, 10}) {
            reject(() -> system.addReview(1, "invalid", rating, "Rejected"));
            check(product.getAllReviews().isEmpty(), "Invalid review was stored");
            check(product.totalRating == 0 && product.averageRating() == 0.0,
                    "Invalid rating changed the empty product");
        }

        system.addReview(1, "low", 1, "Minimum");
        system.addReview(1, "high", 5, "Maximum");
        List<String> expected = Arrays.asList("low: 1/5 → Minimum", "high: 5/5 → Maximum");
        check(product.getAllReviews().equals(expected), "Boundary reviews were not stored");
        check(product.averageRating() == 3.0, "Incorrect boundary average");

        for (int rating : new int[]{-1, 0, 6, 10}) {
            reject(() -> product.addReview(new Review("invalid", rating, "Rejected")));
            check(product.getAllReviews().equals(expected), "Invalid review changed the list");
            check(product.totalRating == 6 && product.averageRating() == 3.0,
                    "Invalid rating changed the existing average");
        }
    }

    private static void testConcurrentAdditions() throws Exception {
        Product product = new Product(1, "Notebook");
        ExecutorService workers = Executors.newFixedThreadPool(8);
        try {
            List<Callable<Void>> tasks = new ArrayList<>();
            for (int i = 0; i < 25; i++) {
                for (int rating : new int[]{1, 5, 0, 6}) {
                    tasks.add(() -> {
                        Review review = new Review("worker", rating, "Concurrent");
                        if (rating < 1 || rating > 5) {
                            reject(() -> product.addReview(review));
                        } else {
                            product.addReview(review);
                        }
                        return null;
                    });
                }
            }
            for (Future<Void> future : workers.invokeAll(tasks, 5, TimeUnit.SECONDS)) {
                future.get();
            }
        } finally {
            workers.shutdownNow();
        }
        check(product.getAllReviews().size() == 50, "Wrong number of stored reviews");
        check(product.totalRating == 150, "Wrong sum after concurrent additions");
        check(product.averageRating() == 3.0, "Wrong average after concurrent additions");
    }

    public static void main(String[] args) throws Exception {
        testInvalidAndBoundaryRatings();
        testConcurrentAdditions();
        System.out.println("ProductReviewSystem tests passed.");
    }
}
