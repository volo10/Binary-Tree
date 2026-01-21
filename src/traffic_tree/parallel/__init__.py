"""
Parallel Processing Module for Traffic Tree

Provides CPU-bound (multiprocessing) and I/O-bound (threading) parallel execution.
Implements parallel processing requirements from submission guidelines.

Building Block Design:
    Input:  Tasks to execute, worker count, execution mode
    Output: Aggregated results from parallel workers
    Setup:  Process pool or thread pool initialization
"""

from traffic_tree.parallel.executor import (
    ParallelExecutor,
    ParallelMode,
    TaskResult,
)
from traffic_tree.parallel.parallel_scenarios import ParallelScenarioRunner
from traffic_tree.parallel.parallel_optimizer import ParallelOptimizer

__all__ = [
    "ParallelExecutor",
    "ParallelMode",
    "TaskResult",
    "ParallelScenarioRunner",
    "ParallelOptimizer",
]
