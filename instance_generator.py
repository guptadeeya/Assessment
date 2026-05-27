"""Provided random instance generator for the MSME scheduling assessment."""

from __future__ import annotations

import random
from typing import Any


def generate_instance(
    n: int,
    K: int,
    d: int = 4,
    conflict_density: float = 0.3,
    seed: int = 42,
) -> dict[str, Any]:
    """Generate a random MSME Credit Pipeline Scheduling instance.

    This mirrors the generator in the assignment brief. Do not modify its
    behaviour if you want benchmark results to be comparable with the prompt.
    """

    random.seed(seed)
    tasks = [f"T{i}" for i in range(n)]
    conflicts = [
        (i, j)
        for i in range(n)
        for j in range(i + 1, n)
        if random.random() < conflict_density
    ]
    cap = [32, 128, 8, 6.0]
    resources = [
        [random.uniform(1, cap[dim] // (n // K + 1)) for dim in range(d)]
        for _ in range(n)
    ]
    capacities = [cap[:] for _ in range(K)]
    windows = [
        (
            lo := random.randint(0, K - 2),
            random.randint(lo + 1, K - 1),
        )
        for _ in range(n)
    ]
    weights = [random.uniform(1, 10) for _ in range(n)]
    return {
        "tasks": tasks,
        "conflicts": conflicts,
        "resources": resources,
        "capacities": capacities,
        "windows": windows,
        "weights": weights,
        "K": K,
    }
