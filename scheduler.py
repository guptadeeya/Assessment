"""Shared scheduling data structures, validation, and penalty utilities."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Any


@dataclass(frozen=True)
class Instance:
    """Parsed scheduling instance with zero-based slot indices."""

    tasks: list[str]
    conflicts: list[tuple[int, int]]
    resources: list[list[float]]
    capacities: list[list[float]]
    windows: list[tuple[int, int]]
    weights: list[float]
    K: int

    @property
    def n(self) -> int:
        return len(self.tasks)

    @property
    def d(self) -> int:
        return len(self.capacities[0]) if self.capacities else 0


@dataclass(frozen=True)
class ScheduleResult:
    """Serializable result object expected by the assignment."""

    assignment: dict[str, int]
    penalty: float
    runtime_ms: int
    feasible: bool
    violation_reason: str

    def to_json(self) -> dict[str, Any]:
        return {
            "assignment": self.assignment,
            "penalty": self.penalty,
            "runtime_ms": self.runtime_ms,
            "feasible": self.feasible,
            "violation_reason": self.violation_reason,
        }


def parse_instance(data: dict[str, Any]) -> Instance:
    """Convert raw JSON into an Instance and check basic structural validity."""

    tasks = list(data["tasks"])
    K = int(data["K"])
    conflicts = [tuple(map(int, edge)) for edge in data["conflicts"]]
    resources = [[float(x) for x in row] for row in data["resources"]]
    capacities = [[float(x) for x in row] for row in data["capacities"]]
    windows = [tuple(map(int, window)) for window in data["windows"]]
    weights = [float(x) for x in data["weights"]]

    n = len(tasks)
    if not (len(resources) == len(windows) == len(weights) == n):
        raise ValueError("tasks, resources, windows, and weights must have equal length")
    if len(capacities) != K:
        raise ValueError("capacities length must equal K")
    if K <= 0:
        raise ValueError("K must be positive")
    if not capacities or not capacities[0]:
        raise ValueError("at least one resource dimension is required")

    d = len(capacities[0])
    if any(len(row) != d for row in capacities):
        raise ValueError("all capacity vectors must have equal dimension")
    if any(len(row) != d for row in resources):
        raise ValueError("all resource vectors must match capacity dimension")
    for i, j in conflicts:
        if i < 0 or j < 0 or i >= n or j >= n or i == j:
            raise ValueError(f"invalid conflict edge {(i, j)}")
    for lo, hi in windows:
        if lo < 0 or hi >= K or lo > hi:
            raise ValueError(f"invalid window {(lo, hi)}")

    return Instance(tasks, conflicts, resources, capacities, windows, weights, K)


def validate_assignment(instance: Instance, assignment: dict[int, int]) -> str:
    """Return an empty string if feasible, otherwise explain the first violation."""

    missing = [i for i in range(instance.n) if i not in assignment]
    if missing:
        return f"missing assignment for task index {missing[0]}"

    for i, slot in assignment.items():
        if slot < 0 or slot >= instance.K:
            return f"task {instance.tasks[i]} assigned to invalid slot {slot}"
        lo, hi = instance.windows[i]
        if slot < lo or slot > hi:
            return f"task {instance.tasks[i]} violates SLA window [{lo}, {hi}]"

    for i, j in instance.conflicts:
        if assignment[i] == assignment[j]:
            return (
                f"conflict violation: {instance.tasks[i]} and "
                f"{instance.tasks[j]} both in slot {assignment[i]}"
            )

    loads = slot_loads(instance, assignment)
    for slot, load in enumerate(loads):
        for dim, used in enumerate(load):
            if used > instance.capacities[slot][dim] + 1e-9:
                return (
                    f"capacity violation: slot {slot}, dimension {dim}, "
                    f"used {used:.4f}, cap {instance.capacities[slot][dim]:.4f}"
                )

    return ""


def slot_loads(instance: Instance, assignment: dict[int, int]) -> list[list[float]]:
    """Aggregate per-slot resource usage for a complete or partial assignment."""

    loads = [[0.0 for _ in range(instance.d)] for _ in range(instance.K)]
    for task_index, slot in assignment.items():
        for dim in range(instance.d):
            loads[slot][dim] += instance.resources[task_index][dim]
    return loads


def extended_penalty(instance: Instance, assignment: dict[int, int]) -> float:
    """Compute base delay plus simple SLA-risk and load-imbalance penalties.

    This is a reference implementation of polynomial-time penalty components.
    You should either justify this exact formula in Task 2 or replace it with
    the penalty you choose in your report.
    """

    base = sum(instance.weights[i] * (assignment[i] + 1) for i in range(instance.n))

    sla_risk = 0.0
    for i in range(instance.n):
        lo, hi = instance.windows[i]
        width = max(1, hi - lo)
        relative_position = (assignment[i] - lo) / width
        sla_risk += instance.weights[i] * relative_position * relative_position

    loads = slot_loads(instance, assignment)
    imbalance = 0.0
    for dim in range(instance.d):
        utilizations = [
            loads[slot][dim] / instance.capacities[slot][dim]
            if instance.capacities[slot][dim] > 0
            else 0.0
            for slot in range(instance.K)
        ]
        mean = sum(utilizations) / instance.K
        imbalance += sum((u - mean) * (u - mean) for u in utilizations)

    return base + 0.75 * sla_risk + 5.0 * imbalance


def schedule_instance(instance: Instance) -> ScheduleResult:
    """Run your original scheduling algorithm and return the assignment.

    Implement the named heuristic from your Task 3 pseudocode here. Keep the
    code close enough to your report that you can trace it on a whiteboard in
    the viva.
    """

    start = perf_counter()

    neighbours = [set() for _ in range(instance.n)]
    for i, j in instance.conflicts:
        neighbours[i].add(j)
        neighbours[j].add(i)

    candidate_slots: list[list[int]] = []
    for i in range(instance.n):
        lo, hi = instance.windows[i]
        slots = [
            slot
            for slot in range(lo, hi + 1)
            if all(
                instance.resources[i][dim] <= instance.capacities[slot][dim] + 1e-9
                for dim in range(instance.d)
            )
        ]
        if not slots:
            runtime_ms = int((perf_counter() - start) * 1000)
            return ScheduleResult(
                {},
                float("inf"),
                runtime_ms,
                False,
                f"task {instance.tasks[i]} has no individually feasible slot",
            )
        candidate_slots.append(slots)

    assignment: dict[int, int] = {}
    unassigned = set(range(instance.n))
    remaining = [capacity[:] for capacity in instance.capacities]
    neighbour_slot_counts = [[0 for _ in range(instance.K)] for _ in range(instance.n)]

    def fits(task: int, slot: int) -> bool:
        return (
            neighbour_slot_counts[task][slot] == 0
            and all(
                instance.resources[task][dim] <= remaining[slot][dim] + 1e-9
                for dim in range(instance.d)
            )
        )

    def slot_score(task: int, slot: int) -> float:
        lo, hi = instance.windows[task]
        width = max(1, hi - lo)
        relative_position = (slot - lo) / width
        score = (
            instance.weights[task] * (slot + 1)
            + 0.75 * instance.weights[task] * relative_position * relative_position
        )
        for dim in range(instance.d):
            cap = instance.capacities[slot][dim]
            if cap > 0:
                used_before = cap - remaining[slot][dim]
                used_after = used_before + instance.resources[task][dim]
                score += 5.0 * (
                    (used_after / cap) * (used_after / cap)
                    - (used_before / cap) * (used_before / cap)
                )
        return score

    while unassigned:
        best_task = -1
        best_slots: list[int] = []
        best_key: tuple[int, int, float, int] | None = None

        for task in unassigned:
            feasible_slots = [
                slot for slot in candidate_slots[task] if fits(task, slot)
            ]
            if not feasible_slots:
                runtime_ms = int((perf_counter() - start) * 1000)
                return ScheduleResult(
                    {},
                    float("inf"),
                    runtime_ms,
                    False,
                    f"no feasible slot remains for task {instance.tasks[task]}",
                )

            colored_neighbour_slots = sum(
                1 for slot in candidate_slots[task] if neighbour_slot_counts[task][slot]
            )
            key = (
                len(feasible_slots),
                -colored_neighbour_slots,
                -instance.weights[task],
                -len(neighbours[task]),
            )
            if best_key is None or key < best_key:
                best_task = task
                best_slots = feasible_slots
                best_key = key

        chosen_slot = min(best_slots, key=lambda slot: slot_score(best_task, slot))
        assignment[best_task] = chosen_slot
        unassigned.remove(best_task)
        for dim in range(instance.d):
            remaining[chosen_slot][dim] -= instance.resources[best_task][dim]
        for neighbour in neighbours[best_task]:
            neighbour_slot_counts[neighbour][chosen_slot] += 1

    runtime_ms = int((perf_counter() - start) * 1000)
    reason = validate_assignment(instance, assignment)
    if reason:
        return ScheduleResult({}, float("inf"), runtime_ms, False, reason)

    named_assignment = {
        instance.tasks[i]: assignment[i] + 1 for i in range(instance.n)
    }
    return ScheduleResult(
        named_assignment,
        extended_penalty(instance, assignment),
        runtime_ms,
        True,
        "",
    )
