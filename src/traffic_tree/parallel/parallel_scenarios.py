"""
Parallel Scenario Runner - Executes scenarios in parallel.

Building Block Design (per submission guidelines):
    Input:  List of ScenarioConfig objects
    Output: List of ScenarioResult objects, execution stats
    Setup:  Worker count, execution mode, timeout

Uses multiprocessing for CPU-bound simulation work.

Complexity Analysis:
    - Single scenario: O(s * n) where s=steps, n=nodes
    - Parallel execution: O(s * n / w) where w=workers
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Optional
import multiprocessing as mp

from traffic_tree.parallel.executor import ParallelExecutor, ParallelMode, TaskResult
from traffic_tree.simulation.scenarios import (
    ScenarioConfig,
    ScenarioResult,
    ScenarioRunner,
)


@dataclass
class ParallelScenarioStats:
    """Statistics from parallel scenario execution."""
    total_scenarios: int
    successful_scenarios: int
    total_time_ms: float
    serial_estimate_ms: float
    speedup_factor: float
    workers_used: int


def _run_single_scenario(scenario_config: ScenarioConfig) -> ScenarioResult:
    """
    Worker function to run a single scenario.

    This function is called by multiprocessing workers.
    Must be at module level for pickling.
    """
    runner = ScenarioRunner(verbose=False)
    return runner.run_scenario(scenario_config)


class ParallelScenarioRunner:
    """
    Runs multiple scenarios in parallel using multiprocessing.

    Building Block Design:
        Input:  scenarios (list of ScenarioConfig)
        Output: results (list of ScenarioResult), stats
        Setup:  max_workers, timeout

    Example:
        runner = ParallelScenarioRunner(max_workers=4)
        results = runner.run_scenarios(scenarios)
        print(f"Speedup: {runner.stats.speedup_factor:.2f}x")
    """

    def __init__(
        self,
        max_workers: Optional[int] = None,
        timeout: float = 300.0,
    ):
        """
        Initialize parallel scenario runner.

        Args:
            max_workers: Number of worker processes (None = CPU count)
            timeout: Maximum time per scenario in seconds
        """
        self.max_workers = max_workers or mp.cpu_count()
        self.timeout = timeout
        self._stats: Optional[ParallelScenarioStats] = None
        self._executor = ParallelExecutor(
            mode=ParallelMode.PROCESS,
            max_workers=self.max_workers,
            timeout=self.timeout,
        )

    def run_scenarios(
        self,
        scenarios: list[ScenarioConfig],
        verbose: bool = True,
    ) -> list[ScenarioResult]:
        """
        Run multiple scenarios in parallel.

        Args:
            scenarios: List of scenario configurations
            verbose: Print progress information

        Returns:
            List of ScenarioResult objects

        Complexity: O((s * n) / w) where s=steps, n=nodes, w=workers
        """
        if verbose:
            print(f"Running {len(scenarios)} scenarios with {self.max_workers} workers...")

        start_time = time.time()

        # Create tasks - use the module-level function with args instead of lambdas
        # This is more compatible with Windows multiprocessing
        tasks = [_run_single_scenario for _ in scenarios]
        task_args = [(s,) for s in scenarios]

        # Execute in parallel
        task_results = self._executor.execute(tasks, task_args)

        total_time = (time.time() - start_time) * 1000

        # Extract scenario results
        results: list[ScenarioResult] = []
        for task_result in task_results:
            if task_result.success and task_result.result is not None:
                results.append(task_result.result)

        # Compute statistics
        serial_estimate = sum(r.execution_time_ms for r in results)
        self._stats = ParallelScenarioStats(
            total_scenarios=len(scenarios),
            successful_scenarios=len(results),
            total_time_ms=total_time,
            serial_estimate_ms=serial_estimate,
            speedup_factor=serial_estimate / total_time if total_time > 0 else 1.0,
            workers_used=self.max_workers,
        )

        if verbose:
            print(f"Completed in {total_time:.2f}ms (speedup: {self._stats.speedup_factor:.2f}x)")

        return results

    def run_all_default_scenarios(self, verbose: bool = True) -> list[ScenarioResult]:
        """
        Run all 10 default scenarios in parallel.

        Returns:
            List of ScenarioResult objects
        """
        runner = ScenarioRunner(verbose=False)
        scenarios = runner.get_scenario_definitions()
        return self.run_scenarios(scenarios, verbose=verbose)

    @property
    def stats(self) -> Optional[ParallelScenarioStats]:
        """Get statistics from last execution."""
        return self._stats

    def generate_report(self, results: list[ScenarioResult]) -> str:
        """Generate report comparing parallel vs serial execution."""
        lines = [
            "=" * 60,
            "PARALLEL SCENARIO EXECUTION REPORT",
            "=" * 60,
            "",
            f"Scenarios Run: {len(results)}",
            f"Workers Used: {self.max_workers}",
            "",
        ]

        if self._stats:
            lines.extend([
                "Performance Metrics:",
                f"  Total Time: {self._stats.total_time_ms:.2f}ms",
                f"  Serial Estimate: {self._stats.serial_estimate_ms:.2f}ms",
                f"  Speedup Factor: {self._stats.speedup_factor:.2f}x",
                "",
            ])

        lines.append("Results Summary:")
        for r in results:
            lines.append(f"  {r.scenario_name}: {r.initial_nodes} -> {r.final_nodes} nodes")

        return "\n".join(lines)
