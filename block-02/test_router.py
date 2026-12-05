"""Tests for router.route(task, providers)."""
import unittest

from router import route


class TestRoute(unittest.TestCase):
    """Test cases for the route function."""

    def setUp(self):
        self.providers = [
            {"id": "p1", "capabilities": ["task-a", "task-b"], "rating": 4, "blocked_tasks": []},
            {"id": "p2", "capabilities": ["task-a", "task-c"], "rating": 3, "blocked_tasks": []},
            {"id": "p3", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
        ]

    def test_basic_routing(self):
        """Should route to highest-rated capable provider."""
        result = route("task-a", self.providers)
        self.assertEqual(result, "p3")

    def test_no_matching_provider(self):
        """Should return None when no provider can handle the task."""
        result = route("task-x", self.providers)
        self.assertIsNone(result)

    def test_blocked_provider_excluded(self):
        """Blocked providers should not be selected."""
        providers_with_block = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": ["task-a"]},
            {"id": "p2", "capabilities": ["task-a"], "rating": 3, "blocked_tasks": []},
        ]
        result = route("task-a", providers_with_block)
        self.assertEqual(result, "p2")

    def test_empty_providers(self):
        """Empty provider list should return None."""
        result = route("task-a", [])
        self.assertIsNone(result)

    def test_missing_capabilities_key(self):
        """Provider without capabilities key should be excluded."""
        providers = [
            {"id": "p1", "rating": 5, "blocked_tasks": []},
            {"id": "p2", "capabilities": ["task-a"], "rating": 3, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p2")

    def test_missing_blocked_tasks_key(self):
        """Provider without blocked_tasks key should not be blocked."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
            {"id": "p2", "capabilities": ["task-a"], "rating": 3},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p1")

    def test_rating_tie_prefers_first(self):
        """When ratings are equal, should prefer the first provider."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
            {"id": "p2", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p1")

    def test_missing_rating_defaults_to_zero(self):
        """Provider without rating should be treated as rating 0."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
            {"id": "p2", "capabilities": ["task-a"], "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p1")

    def test_blocked_tasks_missing_treated_as_empty(self):
        """Missing blocked_tasks means no blocks."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p1")

    def test_capabilities_empty_list_excludes(self):
        """Provider with empty capabilities list should be excluded."""
        providers = [
            {"id": "p1", "capabilities": [], "rating": 5, "blocked_tasks": []},
            {"id": "p2", "capabilities": ["task-a"], "rating": 3, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p2")

    def test_all_blocked(self):
        """All providers blocked should return None."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": ["task-a"]},
            {"id": "p2", "capabilities": ["task-a"], "rating": 3, "blocked_tasks": ["task-a"]},
        ]
        result = route("task-a", providers)
        self.assertIsNone(result)

    def test_capability_list_out_of_order(self):
        """Task can be anywhere in the capabilities list."""
        providers = [
            {"id": "p1", "capabilities": ["task-c", "task-a", "task-b"], "rating": 5, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p1")

    def test_multiple_tasks_different_best(self):
        """Different tasks may route to different providers."""
        result_a = route("task-a", self.providers)
        result_c = route("task-c", self.providers)
        self.assertEqual(result_a, "p3")
        self.assertEqual(result_c, "p2")

    def test_provider_with_single_capability(self):
        """Single-capability provider works when it matches."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p1")

    def test_none_rating_treated_as_zero(self):
        """Explicit None rating should be treated as 0."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": None, "blocked_tasks": []},
            {"id": "p2", "capabilities": ["task-a"], "rating": 3, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p2")

    def test_negative_rating(self):
        """Negative rating should be allowed and lower priority."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": -1, "blocked_tasks": []},
            {"id": "p2", "capabilities": ["task-a"], "rating": 0, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p2")

    def test_task_with_spaces(self):
        """Task names with spaces should work."""
        providers = [
            {"id": "p1", "capabilities": ["task a"], "rating": 5, "blocked_tasks": []},
        ]
        result = route("task a", providers)
        self.assertEqual(result, "p1")

    def test_task_case_sensitive(self):
        """Task matching should be case-sensitive."""
        providers = [
            {"id": "p1", "capabilities": ["Task-A"], "rating": 5, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertIsNone(result)

    def test_mixed_blocked_and_capable(self):
        """Some blocked, some capable but low rating, one high rating."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": ["task-a"]},
            {"id": "p2", "capabilities": ["task-a"], "rating": 1, "blocked_tasks": []},
            {"id": "p3", "capabilities": ["task-a"], "rating": 3, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p3")

    def test_provider_order_respected_for_equal_ratings_complex(self):
        """Complex tie-breaking: order matters among equal ratings."""
        providers = [
            {"id": "first", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
            {"id": "second", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
            {"id": "third", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "first")

    def test_exactly_matching_capability(self):
        """Exact string match required."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 5, "blocked_tasks": []},
        ]
        result = route("task-a ", providers)
        self.assertIsNone(result)

    def test_blocked_list_out_of_order(self):
        """Blocked tasks can be anywhere in the blocked_tasks list."""
        providers = [
            {"id": "p1", "capabilities": ["task-a", "task-b", "task-c"], "rating": 5, "blocked_tasks": ["task-c", "task-a"]},
            {"id": "p2", "capabilities": ["task-a"], "rating": 3, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p2")

    def test_single_provider(self):
        """Single capable provider should be chosen."""
        providers = [
            {"id": "p1", "capabilities": ["task-a"], "rating": 4, "blocked_tasks": []},
        ]
        result = route("task-a", providers)
        self.assertEqual(result, "p1")


if __name__ == "__main__":
    unittest.main()
