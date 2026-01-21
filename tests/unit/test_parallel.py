"""
Unit tests for parallel processing module.

Tests multiprocessing and threading execution modes.
"""

import pytest
import time
from traffic_tree.parallel import (
    ParallelExecutor,
    ParallelMode,
    TaskResult,
    ParallelScenarioRunner,
)
from traffic_tree.simulation.scenarios import ScenarioConfig


def sample_task():
    """Simple task for testing."""
    time.sleep(0.01)
    return 42


def failing_task():
    """Task that raises an exception."""
    raise ValueError("Test error")


def cpu_task(n: int) -> int:
    """CPU-bound task for testing."""
    total = 0
    for i in range(n):
        total += i * i
    return total


class TestParallelExecutor:
    """Tests for ParallelExecutor class."""

    def test_serial_execution(self):
        """Test serial execution mode."""
        executor = ParallelExecutor(mode=ParallelMode.SERIAL)
        tasks = [sample_task for _ in range(5)]

        results = executor.execute(tasks)

        assert len(results) == 5
        assert all(r.success for r in results)
        assert all(r.result == 42 for r in results)

    def test_thread_execution(self):
        """Test threaded execution mode."""
        executor = ParallelExecutor(mode=ParallelMode.THREAD, max_workers=2)
        tasks = [sample_task for _ in range(4)]

        results = executor.execute(tasks)

        assert len(results) == 4
        assert all(r.success for r in results)

    def test_process_execution(self):
        """Test multiprocessing execution mode."""
        executor = ParallelExecutor(mode=ParallelMode.PROCESS, max_workers=2)
        tasks = [cpu_task for _ in range(4)]
        task_args = [(1000,) for _ in range(4)]

        results = executor.execute(tasks, task_args)

        assert len(results) == 4
        assert all(r.success for r in results)
        expected = sum(i * i for i in range(1000))
        assert all(r.result == expected for r in results)

    def test_handles_task_failure(self):
        """Test that executor handles task failures gracefully."""
        executor = ParallelExecutor(mode=ParallelMode.SERIAL)
        tasks = [sample_task, failing_task, sample_task]

        results = executor.execute(tasks)

        assert len(results) == 3
        assert results[0].success
        assert not results[1].success
        assert "Test error" in results[1].error
        assert results[2].success

    def test_stats_computation(self):
        """Test that statistics are computed correctly."""
        executor = ParallelExecutor(mode=ParallelMode.SERIAL)
        tasks = [sample_task for _ in range(3)]

        executor.execute(tasks)

        stats = executor.stats
        assert stats is not None
        assert stats.total_tasks == 3
        assert stats.successful_tasks == 3
        assert stats.failed_tasks == 0
        assert stats.total_time_ms > 0

    def test_task_result_ordering(self):
        """Test that results maintain task order."""
        executor = ParallelExecutor(mode=ParallelMode.THREAD, max_workers=4)

        def numbered_task(n):
            time.sleep(0.01 * (5 - n))  # Vary sleep time
            return n

        tasks = [numbered_task for _ in range(5)]
        task_args = [(i,) for i in range(5)]

        results = executor.execute(tasks, task_args)

        assert [r.task_id for r in results] == [0, 1, 2, 3, 4]
        assert [r.result for r in results] == [0, 1, 2, 3, 4]


class TestTaskResult:
    """Tests for TaskResult dataclass."""

    def test_successful_result(self):
        """Test successful task result."""
        result = TaskResult(
            task_id=1,
            success=True,
            result=100,
            execution_time_ms=50.0,
        )
        assert result.success
        assert result.result == 100
        assert result.error is None

    def test_failed_result(self):
        """Test failed task result."""
        result = TaskResult(
            task_id=2,
            success=False,
            result=None,
            error="Task failed",
        )
        assert not result.success
        assert result.error == "Task failed"


class TestParallelScenarioRunner:
    """Tests for ParallelScenarioRunner."""

    def test_runs_scenarios_in_parallel(self):
        """Test parallel scenario execution."""
        runner = ParallelScenarioRunner(max_workers=2)

        scenarios = [
            ScenarioConfig(
                name=f"Test{i}",
                description="Test scenario",
                initial_levels=4,
                simulation_steps=5,
                random_seed=i,
            )
            for i in range(3)
        ]

        results = runner.run_scenarios(scenarios, verbose=False)

        assert len(results) == 3
        assert all(r.scenario_name.startswith("Test") for r in results)

    def test_stats_available_after_run(self):
        """Test that statistics are available after running."""
        runner = ParallelScenarioRunner(max_workers=2)

        scenarios = [
            ScenarioConfig(
                name="Quick",
                description="Quick test",
                initial_levels=3,
                simulation_steps=2,
                random_seed=42,
            )
        ]

        runner.run_scenarios(scenarios, verbose=False)

        stats = runner.stats
        assert stats is not None
        assert stats.total_scenarios == 1
        assert stats.successful_scenarios == 1
        assert stats.total_time_ms > 0

    def test_generate_report(self):
        """Test report generation."""
        runner = ParallelScenarioRunner(max_workers=1)

        scenarios = [
            ScenarioConfig(
                name="ReportTest",
                description="Test for report",
                initial_levels=3,
                simulation_steps=2,
            )
        ]

        results = runner.run_scenarios(scenarios, verbose=False)
        report = runner.generate_report(results)

        assert "PARALLEL SCENARIO EXECUTION REPORT" in report
        assert "ReportTest" in report
        assert "Workers Used" in report
