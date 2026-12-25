import importlib.util
import pathlib
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter


ROOT = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "load_balancer", ROOT / "02.DesignALoadBalancerSystem.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class WeightedRoundRobinTests(unittest.TestCase):
    def test_health_changes_and_distribution(self):
        lb = module.LoadBalancer("weighted_round_robin")
        a = module.Server("a", "a", 1)
        b = module.Server("b", "b", 3)
        lb.add_server(a)
        lb.add_server(b)
        self.assertEqual(Counter(lb.select_server().id for _ in range(8)),
                         {"a": 2, "b": 6})
        b.mark_unhealthy()
        self.assertEqual([lb.select_server().id for _ in range(8)], ["a"] * 8)
        a.mark_unhealthy()
        self.assertIsNone(lb.select_server())
        b.mark_healthy()
        self.assertEqual([lb.select_server().id for _ in range(4)], ["b"] * 4)
        a.mark_healthy()
        self.assertEqual(Counter(lb.select_server().id for _ in range(8)),
                         {"a": 2, "b": 6})

    def test_removal_and_replacement(self):
        lb = module.LoadBalancer("weighted_round_robin")
        lb.add_server(module.Server("a", "a", 1))
        lb.add_server(module.Server("b", "b", 3))
        lb.remove_server("b")
        replacement = module.Server("a", "replacement", 2)
        lb.add_server(replacement)
        self.assertTrue(all(lb.select_server() is replacement for _ in range(5)))

    @unittest.skipUnless(shutil.which("javac") and shutil.which("java"),
                         "Java JDK required")
    def test_java_regressions(self):
        with tempfile.TemporaryDirectory() as directory:
            target = pathlib.Path(directory)
            shutil.copyfile(ROOT / "02.DesignALoadBalancerSystem.java",
                            target / "LoadBalancerDemo.java")
            shutil.copyfile(ROOT / "LoadBalancerWeightedTest.java",
                            target / "LoadBalancerWeightedTest.java")
            subprocess.run(["javac", "LoadBalancerDemo.java", "LoadBalancerWeightedTest.java"],
                           cwd=target, check=True)
            subprocess.run(["java", "LoadBalancerWeightedTest"], cwd=target, check=True)


if __name__ == "__main__":
    unittest.main()
