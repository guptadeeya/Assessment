"""Unit-test starting points for the required assessment edge cases."""

from __future__ import annotations

import unittest

from scheduler import parse_instance, schedule_instance, validate_assignment


def base_instance() -> dict:
    return {
        "tasks": ["T0"],
        "conflicts": [],
        "resources": [[1.0, 1.0, 0.0, 0.1]],
        "capacities": [[4.0, 4.0, 1.0, 1.0]],
        "windows": [(0, 0)],
        "weights": [1.0],
        "K": 1,
    }


class SchedulerTests(unittest.TestCase):
    @unittest.skip("Enable after implementing schedule_instance()")
    def test_single_task_instance(self) -> None:
        data = base_instance()
        result = schedule_instance(parse_instance(data))
        self.assertTrue(result.feasible, result.violation_reason)

    @unittest.skip("Enable after implementing schedule_instance()")
    def test_all_conflict_graph_chromatic_number_greater_than_k(self) -> None:
        data = {
            "tasks": ["T0", "T1", "T2"],
            "conflicts": [(0, 1), (0, 2), (1, 2)],
            "resources": [[1.0, 1.0, 0.0, 0.1] for _ in range(3)],
            "capacities": [[4.0, 4.0, 1.0, 1.0] for _ in range(2)],
            "windows": [(0, 1), (0, 1), (0, 1)],
            "weights": [1.0, 1.0, 1.0],
            "K": 2,
        }
        result = schedule_instance(parse_instance(data))
        self.assertFalse(result.feasible)

    @unittest.skip("Enable after implementing schedule_instance()")
    def test_zero_capacity_slot(self) -> None:
        data = base_instance()
        data["capacities"] = [[0.0, 0.0, 0.0, 0.0]]
        result = schedule_instance(parse_instance(data))
        self.assertFalse(result.feasible)

    def test_tight_sla_windows_validation(self) -> None:
        data = {
            "tasks": ["T0", "T1"],
            "conflicts": [],
            "resources": [[1.0, 1.0, 0.0, 0.1], [1.0, 1.0, 0.0, 0.1]],
            "capacities": [[4.0, 4.0, 1.0, 1.0], [4.0, 4.0, 1.0, 1.0]],
            "windows": [(0, 0), (1, 1)],
            "weights": [1.0, 1.0],
            "K": 2,
        }
        instance = parse_instance(data)
        reason = validate_assignment(instance, {0: 1, 1: 1})
        self.assertIn("SLA", reason)


if __name__ == "__main__":
    unittest.main()
