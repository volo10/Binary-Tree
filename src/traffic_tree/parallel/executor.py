"""
Parallel Executor - Core parallel processing infrastructure.

Building Block Design (per submission guidelines):
    Input:  List of callable tasks, number of workers
    Output: List of TaskResult objects with execution metrics
    Setup:  Pool type (process/thread), timeout settings

CPU-bound tasks: Use multiprocessing (ProcessPoolExecutor)
I/O-bound tasks: Use threading (ThreadPoolExecutor)

Complexity Analysis:
    - Task distribution: O(n) where n = number of tasks
    - Parallel execution: O(n/w) where w = number of workers
    - Result collection: O(n)
"""

from __future__ import annotations

import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, Future
from concurrent.futures import as_completed, TimeoutError as FuturesTimeoutError
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Any, Optional
import multiprocessing as mp


class ParallelMode(Enum):
    """Execution mode for parallel tasks."""
    PROCESS = "process"  # CPU-bound: multiprocessing
    THREAD = "thread"    # I/O-bound: threading
    SERIAL = "serial"    # Sequential execution (for comparison)


@dataclass
class TaskResult:
    """
    Result from parallel task execution.

    Building Block Output specification.
    """
    task_id: int
    success: bool
    result: Any
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    worker_id: Optional[int] = None


@dataclass
class ParallelStats:
    """Statistics from parallel execution."""
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    total_time_ms: float
    avg_task_time_ms: float
    speedup_factor: float  # Compared to serial execution
    workers_used: int


class ParallelExecutor:
    """
    Executes tasks in parallel using multiprocessing or threading.

    Building Block Design:
        Input:  tasks (list of callables), mode, workers
        Output: TaskResult list, ParallelStats
        Setup:  max_workers, timeout, mode selection

    Usage:
        executor = ParallelExecutor(mode=ParallelMode.PROCESS, max_workers=4)
        results = executor.execute(tasks)
    """

    def __init__(
        self,
        mode: ParallelMode = ParallelMode.PROCESS,
        max_workers: Optional[int] = None,
        timeout: float = 300.0,
    ):
        """
        Initialize parallel executor.

        Args:
            mode: PROCESS for CPU-bound, THREAD for I/O-bound
            max_workers: Number of workers (None = CPU count)
            timeout: Maximum time per task in seconds
        """
        self.mode = mode
        self.max_workers = max_workers or mp.cpu_count()
        self.timeout = timeout
        self._stats: Optional[ParallelStats] = None

    def execute(
        self,
        tasks: list[Callable[[], Any]],
        task_args: Optional[list[tuple]] = None,
    ) -> list[TaskResult]:
        """
        Execute tasks in parallel.

        Args:
            tasks: List of callable functions
            task_args: Optional arguments for each task

        Returns:
            List of TaskResult objects

        Complexity: O(n/w) where n=tasks, w=workers
        """
        if self.mode == ParallelMode.SERIAL:
            return self._execute_serial(tasks, task_args)

        start_time = time.time()
        results: list[TaskResult] = []

        # Select executor based on mode
        ExecutorClass = (
            ProcessPoolExecutor if self.mode == ParallelMode.PROCESS
            else ThreadPoolExecutor
        )

        with ExecutorClass(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_task: dict[Future, int] = {}

            for i, task in enumerate(tasks):
                args = task_args[i] if task_args else ()
                future = executor.submit(self._execute_task, task, i, args)
                future_to_task[future] = i

            # Collect results as they complete
            for future in as_completed(future_to_task):
                task_id = future_to_task[future]
                try:
                    result = future.result(timeout=self.timeout)
                    results.append(result)
                except FuturesTimeoutError:
                    results.append(TaskResult(
                        task_id=task_id,
                        success=False,
                        result=None,
                        error="Task timed out",
                    ))
                except Exception as e:
                    results.append(TaskResult(
                        task_id=task_id,
                        success=False,
                        result=None,
                        error=str(e),
                    ))

        # Sort by task_id to maintain order
        results.sort(key=lambda r: r.task_id)

        total_time = (time.time() - start_time) * 1000
        self._compute_stats(results, total_time)

        return results

    def _execute_task(
        self,
        task: Callable,
        task_id: int,
        args: tuple,
    ) -> TaskResult:
        """Execute single task with timing."""
        start = time.time()
        try:
            result = task(*args) if args else task()
            return TaskResult(
                task_id=task_id,
                success=True,
                result=result,
                execution_time_ms=(time.time() - start) * 1000,
            )
        except Exception as e:
            return TaskResult(
                task_id=task_id,
                success=False,
                result=None,
                error=str(e),
                execution_time_ms=(time.time() - start) * 1000,
            )

    def _execute_serial(
        self,
        tasks: list[Callable],
        task_args: Optional[list[tuple]],
    ) -> list[TaskResult]:
        """Execute tasks serially for comparison."""
        start_time = time.time()
        results = []

        for i, task in enumerate(tasks):
            args = task_args[i] if task_args else ()
            result = self._execute_task(task, i, args)
            results.append(result)

        total_time = (time.time() - start_time) * 1000
        self._compute_stats(results, total_time)
        return results

    def _compute_stats(self, results: list[TaskResult], total_time: float) -> None:
        """Compute execution statistics."""
        successful = [r for r in results if r.success]
        avg_time = (
            sum(r.execution_time_ms for r in results) / len(results)
            if results else 0
        )

        # Estimate serial time for speedup calculation
        estimated_serial = sum(r.execution_time_ms for r in results)
        speedup = estimated_serial / total_time if total_time > 0 else 1.0

        self._stats = ParallelStats(
            total_tasks=len(results),
            successful_tasks=len(successful),
            failed_tasks=len(results) - len(successful),
            total_time_ms=total_time,
            avg_task_time_ms=avg_time,
            speedup_factor=speedup,
            workers_used=self.max_workers,
        )

    @property
    def stats(self) -> Optional[ParallelStats]:
        """Get statistics from last execution."""
        return self._stats
