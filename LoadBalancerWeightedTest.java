import java.util.HashMap;
import java.util.Map;

public class LoadBalancerWeightedTest {
    static void check(boolean condition) {
        if (!condition) throw new AssertionError();
    }

    static Map<String, Integer> sample(LoadBalancerDemo.LoadBalancer lb, int count) {
        Map<String, Integer> result = new HashMap<>();
        for (int i = 0; i < count; i++) {
            LoadBalancerDemo.Server server = lb.selectServer();
            check(server != null && server.healthy);
            result.merge(server.id, 1, Integer::sum);
        }
        return result;
    }

    public static void main(String[] args) {
        LoadBalancerDemo.LoadBalancer lb = new LoadBalancerDemo.LoadBalancer("weighted_round_robin");
        LoadBalancerDemo.Server a = new LoadBalancerDemo.Server("a", "a", 1);
        LoadBalancerDemo.Server b = new LoadBalancerDemo.Server("b", "b", 3);
        lb.addServer(a);
        lb.addServer(b);
        Map<String, Integer> expected = new HashMap<>();
        expected.put("a", 2);
        expected.put("b", 6);
        check(sample(lb, 8).equals(expected));
        b.markHealthy(false);
        check(sample(lb, 8).get("a") == 8);
        a.markHealthy(false);
        check(lb.selectServer() == null);
        b.markHealthy(true);
        check(sample(lb, 4).get("b") == 4);
        a.markHealthy(true);
        check(sample(lb, 8).equals(expected));
        lb.removeServer("b");
        LoadBalancerDemo.Server replacement = new LoadBalancerDemo.Server("a", "replacement", 2);
        lb.addServer(replacement);
        for (int i = 0; i < 5; i++) check(lb.selectServer() == replacement);
    }
}
