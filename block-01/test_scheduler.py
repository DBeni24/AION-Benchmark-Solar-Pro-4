"""Tests for scheduler.pick function."""
import pytest
from scheduler import pick


class TestPick:
    """Test cases for the pick function."""

    def test_available_false_returns_none(self):
        """When available is False, should return None regardless of jobs."""
        jobs = [{"id": "job1", "priority": 5, "cost": 10, "state": "queued"}]
        result = pick(jobs, available=False, remaining=100)
        assert result is None

    def test_empty_jobs_returns_none(self):
        """Empty jobs list should return None."""
        result = pick([], available=True, remaining=100)
        assert result is None

    def test_no_queued_jobs_returns_none(self):
        """Only non-queued jobs should return None."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 10, "state": "running"},
            {"id": "job2", "priority": 3, "cost": 5, "state": "completed"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result is None

    def test_excludes_cancelled_jobs(self):
        """Cancelled jobs should not be selected."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 10, "state": "cancelled"},
            {"id": "job2", "priority": 3, "cost": 5, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "job2"

    def test_cost_must_fit_in_remaining(self):
        """Job with cost > remaining should not be selected."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 100, "state": "queued"},
            {"id": "job2", "priority": 3, "cost": 50, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=75)
        assert result == "job2"

    def test_cost_equal_to_remaining_allowed(self):
        """Job with cost == remaining should be allowed."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 100, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "job1"

    def test_negative_cost_excluded(self):
        """Negative cost should be excluded."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": -10, "state": "queued"},
            {"id": "job2", "priority": 3, "cost": 10, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "job2"

    def test_zero_cost_allowed(self):
        """Zero cost is valid (non-negative)."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 0, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=0)
        assert result == "job1"

    def test_higher_priority_wins(self):
        """Higher priority job should be selected."""
        jobs = [
            {"id": "job1", "priority": 3, "cost": 10, "state": "queued"},
            {"id": "job2", "priority": 5, "cost": 10, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "job2"

    def test_equal_priority_preserves_input_order(self):
        """For equal priority, earlier job in input should win."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 10, "state": "queued"},
            {"id": "job2", "priority": 5, "cost": 10, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "job1"

    def test_priority_tie_with_mixed_states(self):
        """Equal priority with different states: queued wins."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 10, "state": "queued"},
            {"id": "job2", "priority": 5, "cost": 10, "state": "running"},
            {"id": "job3", "priority": 5, "cost": 10, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "job1"

    def test_integer_cost_required(self):
        """Non-integer cost should be excluded."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 10.5, "state": "queued"},
            {"id": "job2", "priority": 3, "cost": 10, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "job2"

    def test_string_cost_excluded(self):
        """String cost should be excluded."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": "10", "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result is None

    def test_missing_cost_key_excluded(self):
        """Missing cost key should be excluded."""
        jobs = [
            {"id": "job1", "priority": 5, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result is None

    def test_missing_state_key_excluded(self):
        """Missing state key should be excluded."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 10},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result is None

    def test_input_not_modified(self):
        """The input jobs list should not be modified."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": 10, "state": "queued"},
        ]
        original_jobs = [dict(job) for job in jobs]
        pick(jobs, available=True, remaining=100)
        assert jobs == original_jobs

    def test_multiple_valid_jobs_highest_priority(self):
        """Among multiple valid jobs, highest priority wins."""
        jobs = [
            {"id": "low", "priority": 1, "cost": 10, "state": "queued"},
            {"id": "med", "priority": 5, "cost": 10, "state": "queued"},
            {"id": "high", "priority": 10, "cost": 10, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "high"

    def test_complex_scenario(self):
        """Complex scenario with mixed jobs."""
        jobs = [
            {"id": "j1", "priority": 5, "cost": 100, "state": "queued"},
            {"id": "j2", "priority": 10, "cost": 50, "state": "running"},
            {"id": "j3", "priority": 8, "cost": 30, "state": "queued"},
            {"id": "j4", "priority": 9, "cost": 40, "state": "queued"},
            {"id": "j5", "priority": 9, "cost": 20, "state": "queued"},
            {"id": "j6", "priority": 10, "cost": -5, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "j4"

    def test_single_queued_job_selected(self):
        """Single queued job should be selected."""
        jobs = [
            {"id": "job1", "priority": 1, "cost": 10, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result == "job1"

    def test_none_cost_excluded(self):
        """None cost should be excluded."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": None, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result is None

    def test_boolean_cost_excluded(self):
        """Boolean cost should be excluded."""
        jobs = [
            {"id": "job1", "priority": 5, "cost": True, "state": "queued"},
        ]
        result = pick(jobs, available=True, remaining=100)
        assert result is None
