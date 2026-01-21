"""
Edge Cases Tests for Traffic Tree.

Tests boundary conditions and edge cases as required by submission guidelines.
"""

import pytest
from traffic_tree.core.validation import (
    ValidationError,
    validate_positive_int,
    validate_positive_float,
    validate_range,
    validate_tree_levels,
    validate_budget,
    InputValidator,
)
from traffic_tree import TrafficControlTree, Config
from traffic_tree.core.config import TreeConfig, SimulationConfig


class TestValidationEdgeCases:
    """Edge cases for input validation."""

    def test_validate_positive_int_zero(self):
        """Test zero is rejected by default."""
        with pytest.raises(ValidationError):
            validate_positive_int(0, "test")

    def test_validate_positive_int_negative(self):
        """Test negative values are rejected."""
        with pytest.raises(ValidationError):
            validate_positive_int(-1, "test")

    def test_validate_positive_int_string(self):
        """Test string values are rejected."""
        with pytest.raises(ValidationError):
            validate_positive_int("5", "test")

    def test_validate_positive_int_float(self):
        """Test float values are rejected for int validation."""
        with pytest.raises(ValidationError):
            validate_positive_int(5.5, "test")

    def test_validate_positive_float_string(self):
        """Test string values are rejected for float."""
        with pytest.raises(ValidationError):
            validate_positive_float("5.0", "test")

    def test_validate_positive_float_accepts_int(self):
        """Test int values are accepted for float validation."""
        result = validate_positive_float(5, "test")
        assert result == 5.0
        assert isinstance(result, float)

    def test_validate_range_boundary_min(self):
        """Test value at minimum boundary."""
        result = validate_range(0.0, "test", 0.0, 10.0)
        assert result == 0.0

    def test_validate_range_boundary_max(self):
        """Test value at maximum boundary."""
        result = validate_range(10.0, "test", 0.0, 10.0)
        assert result == 10.0

    def test_validate_range_below_min(self):
        """Test value below minimum."""
        with pytest.raises(ValidationError):
            validate_range(-0.1, "test", 0.0, 10.0)

    def test_validate_range_above_max(self):
        """Test value above maximum."""
        with pytest.raises(ValidationError):
            validate_range(10.1, "test", 0.0, 10.0)

    def test_validate_tree_levels_max(self):
        """Test maximum allowed tree levels."""
        result = validate_tree_levels(20)
        assert result == 20

    def test_validate_tree_levels_exceeds_max(self):
        """Test tree levels exceeding maximum."""
        with pytest.raises(ValidationError):
            validate_tree_levels(21)

    def test_validate_budget_very_small(self):
        """Test very small budget values."""
        result = validate_budget(0.1, "energy")
        assert result == 0.1

    def test_validate_budget_too_small(self):
        """Test budget below minimum."""
        with pytest.raises(ValidationError):
            validate_budget(0.05, "energy")


class TestInputValidatorEdgeCases:
    """Edge cases for InputValidator class."""

    def test_tree_config_min_tokens_exceeds_max(self):
        """Test min_tokens cannot exceed max_tokens."""
        with pytest.raises(ValidationError):
            InputValidator.validate_simulation_config(
                min_tokens=100,
                max_tokens=50,
                steps=20,
            )

    def test_simulation_config_zero_min_tokens(self):
        """Test zero min_tokens is allowed."""
        result = InputValidator.validate_simulation_config(
            min_tokens=0,
            max_tokens=50,
            steps=20,
        )
        assert result["min_tokens"] == 0

    def test_simulation_config_max_steps(self):
        """Test maximum simulation steps."""
        result = InputValidator.validate_simulation_config(
            min_tokens=5,
            max_tokens=50,
            steps=10000,
        )
        assert result["steps"] == 10000

    def test_simulation_config_exceeds_max_steps(self):
        """Test simulation steps exceeding maximum."""
        with pytest.raises(ValidationError):
            InputValidator.validate_simulation_config(
                min_tokens=5,
                max_tokens=50,
                steps=10001,
            )


class TestTreeEdgeCases:
    """Edge cases for tree operations."""

    def test_tree_minimum_levels(self):
        """Test tree with minimum levels (1)."""
        config = Config(
            tree=TreeConfig(initial_levels=1, token_threshold=100),
            simulation=SimulationConfig(),
        )
        tree = TrafficControlTree(config)
        stats = tree.get_stats()
        assert stats.total_nodes == 1
        assert stats.total_leaves == 1

    def test_tree_two_levels(self):
        """Test tree with 2 levels."""
        config = Config(
            tree=TreeConfig(initial_levels=2, token_threshold=100),
            simulation=SimulationConfig(),
        )
        tree = TrafficControlTree(config)
        stats = tree.get_stats()
        assert stats.total_nodes == 3  # 2^2 - 1

    def test_tree_simulation_with_zero_traffic(self):
        """Test simulation when no tokens are added."""
        config = Config(
            tree=TreeConfig(initial_levels=4, token_threshold=100),
            simulation=SimulationConfig(min_tokens_per_step=0, max_tokens_per_step=0),
        )
        tree = TrafficControlTree(config)
        tree.simulate_traffic()
        stats = tree.get_stats()
        assert stats.total_tokens == 0

    def test_tree_high_threshold_no_expansion(self):
        """Test that high threshold prevents expansion."""
        config = Config(
            tree=TreeConfig(initial_levels=3, token_threshold=10000),
            simulation=SimulationConfig(min_tokens_per_step=10, max_tokens_per_step=50),
        )
        tree = TrafficControlTree(config)
        initial_nodes = tree.get_stats().total_nodes

        for _ in range(10):
            tree.simulate_traffic()
            tree.balance()

        final_nodes = tree.get_stats().total_nodes
        assert final_nodes == initial_nodes  # No expansion

    def test_tree_low_threshold_forces_expansion(self):
        """Test that low threshold forces expansion."""
        config = Config(
            tree=TreeConfig(initial_levels=2, token_threshold=5),
            simulation=SimulationConfig(min_tokens_per_step=10, max_tokens_per_step=20),
        )
        tree = TrafficControlTree(config)
        initial_nodes = tree.get_stats().total_nodes

        for _ in range(5):
            tree.simulate_traffic()
            tree.balance()

        final_nodes = tree.get_stats().total_nodes
        assert final_nodes > initial_nodes  # Expansion occurred


class TestOptimizationEdgeCases:
    """Edge cases for optimization module."""

    def test_single_agent_single_node(self):
        """Test optimization with minimal problem size."""
        from traffic_tree.optimization import (
            solve_allocation, Agent, NodeTask
        )

        agents = [Agent(id=1, name="A1", capacity=1, energy_cost=10, time_cost=5)]
        nodes = [NodeTask(id=1, level=1, weight=1.0)]

        result = solve_allocation(
            agents=agents,
            nodes=nodes,
            energy_budget=100,
            time_budget=100,
        )

        assert result.is_optimal
        assert len(result.assignments) == 1
        assert result.assignments[1] == 1

    def test_insufficient_capacity(self):
        """Test when total agent capacity is insufficient."""
        from traffic_tree.optimization import solve_allocation, Agent, NodeTask

        agents = [Agent(id=1, name="A1", capacity=1, energy_cost=10, time_cost=5)]
        nodes = [
            NodeTask(id=1, level=1, weight=1.0),
            NodeTask(id=2, level=1, weight=1.0),
        ]

        result = solve_allocation(
            agents=agents,
            nodes=nodes,
            energy_budget=100,
            time_budget=100,
        )

        # Should be infeasible
        assert not result.is_optimal

    def test_tight_energy_budget(self):
        """Test with very tight energy budget."""
        from traffic_tree.optimization import (
            solve_allocation, create_bst_nodes, create_default_agents
        )

        agents = create_default_agents(16)
        nodes = create_bst_nodes(4)  # 15 nodes

        result = solve_allocation(
            agents=agents,
            nodes=nodes,
            energy_budget=50,  # Very tight
            time_budget=100,
        )

        # May be infeasible depending on exact costs
        # Just check it doesn't crash
        assert result.status in ["Optimal", "Infeasible"]


class TestParallelEdgeCases:
    """Edge cases for parallel processing."""

    def test_empty_task_list(self):
        """Test parallel executor with empty task list."""
        from traffic_tree.parallel import ParallelExecutor, ParallelMode

        executor = ParallelExecutor(mode=ParallelMode.SERIAL)
        results = executor.execute([])
        assert len(results) == 0

    def test_single_task(self):
        """Test parallel executor with single task."""
        from traffic_tree.parallel import ParallelExecutor, ParallelMode

        executor = ParallelExecutor(mode=ParallelMode.SERIAL)
        results = executor.execute([lambda: 42])
        assert len(results) == 1
        assert results[0].result == 42

    def test_all_tasks_fail(self):
        """Test when all parallel tasks fail."""
        from traffic_tree.parallel import ParallelExecutor, ParallelMode

        def failing():
            raise ValueError("Intentional failure")

        executor = ParallelExecutor(mode=ParallelMode.SERIAL)
        results = executor.execute([failing, failing, failing])

        assert len(results) == 3
        assert all(not r.success for r in results)
        assert all("failure" in r.error.lower() for r in results)
