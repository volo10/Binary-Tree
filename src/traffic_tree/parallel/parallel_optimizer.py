"""
Parallel Optimizer - Runs sensitivity analysis in parallel.

Building Block Design (per submission guidelines):
    Input:  Agent/node configurations, parameter ranges
    Output: Optimization results for each parameter combination
    Setup:  Worker count, parameter grid

CPU-bound LP solving benefits from multiprocessing.

Complexity Analysis:
    - Single optimization: O(n * m) setup + solver time
    - Parallel grid search: O(grid_size / workers)
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Optional
import multiprocessing as mp

from traffic_tree.parallel.executor import ParallelExecutor, ParallelMode


@dataclass
class GridPoint:
    """Single point in parameter grid."""
    energy_budget: float
    time_budget: float
    result_cost: Optional[float] = None
    is_feasible: bool = True


@dataclass
class ParallelOptimizationStats:
    """Statistics from parallel optimization."""
    grid_points: int
    feasible_solutions: int
    total_time_ms: float
    speedup_factor: float
    best_cost: Optional[float] = None


def _solve_at_point(args: tuple) -> GridPoint:
    """
    Worker function to solve optimization at a grid point.

    Must be at module level for multiprocessing.
    """
    energy, time_val, agents, nodes = args

    try:
        from traffic_tree.optimization import solve_allocation
        result = solve_allocation(
            agents=agents,
            nodes=nodes,
            energy_budget=energy,
            time_budget=time_val,
        )
        return GridPoint(
            energy_budget=energy,
            time_budget=time_val,
            result_cost=result.objective_value if result.is_optimal else None,
            is_feasible=result.is_optimal,
        )
    except Exception:
        return GridPoint(
            energy_budget=energy,
            time_budget=time_val,
            result_cost=None,
            is_feasible=False,
        )


class ParallelOptimizer:
    """
    Runs parallel grid search for optimization sensitivity analysis.

    Building Block Design:
        Input:  agents, nodes, parameter grid
        Output: GridPoint results, best solution
        Setup:  max_workers, grid resolution

    Example:
        optimizer = ParallelOptimizer(agents, nodes)
        results = optimizer.grid_search(
            energy_range=(400, 1000),
            time_range=(50, 120),
            steps=10
        )
    """

    def __init__(
        self,
        agents: list,
        nodes: list,
        max_workers: Optional[int] = None,
    ):
        """
        Initialize parallel optimizer.

        Args:
            agents: List of Agent objects
            nodes: List of NodeTask objects
            max_workers: Number of worker processes
        """
        self.agents = agents
        self.nodes = nodes
        self.max_workers = max_workers or mp.cpu_count()
        self._stats: Optional[ParallelOptimizationStats] = None
        self._executor = ParallelExecutor(
            mode=ParallelMode.PROCESS,
            max_workers=self.max_workers,
        )

    def grid_search(
        self,
        energy_range: tuple[float, float] = (400.0, 1000.0),
        time_range: tuple[float, float] = (50.0, 120.0),
        steps: int = 10,
        verbose: bool = True,
    ) -> list[GridPoint]:
        """
        Perform parallel grid search over parameter space.

        Args:
            energy_range: (min, max) energy budget
            time_range: (min, max) time budget
            steps: Number of steps in each dimension

        Returns:
            List of GridPoint results

        Complexity: O(steps^2 / workers)
        """
        if verbose:
            print(f"Grid search: {steps}x{steps} points with {self.max_workers} workers...")

        start_time = time.time()

        # Generate grid points
        energy_step = (energy_range[1] - energy_range[0]) / (steps - 1)
        time_step = (time_range[1] - time_range[0]) / (steps - 1)

        task_args = []
        for i in range(steps):
            for j in range(steps):
                energy = energy_range[0] + i * energy_step
                time_val = time_range[0] + j * time_step
                task_args.append((energy, time_val, self.agents, self.nodes))

        # Execute in parallel
        tasks = [_solve_at_point for _ in task_args]
        task_results = self._executor.execute(tasks, task_args)

        total_time = (time.time() - start_time) * 1000

        # Extract grid points
        grid_points = []
        for task_result in task_results:
            if task_result.success and task_result.result is not None:
                grid_points.append(task_result.result)

        # Compute statistics
        feasible = [p for p in grid_points if p.is_feasible]
        best_cost = min((p.result_cost for p in feasible if p.result_cost), default=None)

        self._stats = ParallelOptimizationStats(
            grid_points=len(grid_points),
            feasible_solutions=len(feasible),
            total_time_ms=total_time,
            speedup_factor=self._executor.stats.speedup_factor if self._executor.stats else 1.0,
            best_cost=best_cost,
        )

        if verbose:
            print(f"Completed in {total_time:.2f}ms, {len(feasible)} feasible solutions")

        return grid_points

    @property
    def stats(self) -> Optional[ParallelOptimizationStats]:
        """Get statistics from last execution."""
        return self._stats

    def find_pareto_frontier(
        self,
        energy_range: tuple[float, float],
        time_range: tuple[float, float],
        steps: int = 20,
    ) -> list[GridPoint]:
        """
        Find Pareto-optimal solutions along the frontier.

        Returns points where improving one objective worsens another.
        """
        all_points = self.grid_search(energy_range, time_range, steps, verbose=False)
        feasible = [p for p in all_points if p.is_feasible and p.result_cost is not None]

        if not feasible:
            return []

        # Sort by cost
        feasible.sort(key=lambda p: p.result_cost)

        # Find Pareto frontier
        frontier = []
        min_resources = float('inf')

        for point in feasible:
            resources = point.energy_budget + point.time_budget
            if resources < min_resources:
                frontier.append(point)
                min_resources = resources

        return frontier
