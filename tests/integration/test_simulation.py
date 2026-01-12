"""Integration tests for full simulation workflow."""

import pytest
from traffic_tree.core.config import Config
from traffic_tree.simulation.traffic_controller import TrafficControlTree


class TestSimulationWorkflow:
    """Integration tests for complete simulation."""

    def test_basic_simulation(self, small_tree_config):
        """Test basic simulation workflow."""
        tree = TrafficControlTree(small_tree_config)

        # Initial state
        stats = tree.get_stats()
        assert stats.total_nodes == 7  # 3 levels
        assert stats.total_tokens == 0

        # Simulate traffic
        tree.simulate_traffic()
        stats = tree.get_stats()
        assert stats.total_tokens > 0

    def test_simulation_with_balancing(self, small_tree_config):
        """Test simulation triggers balancing."""
        small_tree_config.tree.token_threshold = 30  # Low threshold
        small_tree_config.simulation.min_tokens_per_step = 20
        small_tree_config.simulation.max_tokens_per_step = 40

        tree = TrafficControlTree(small_tree_config)
        initial_nodes = tree.get_stats().total_nodes

        # Run multiple steps to trigger balancing
        for _ in range(5):
            tree.simulate_traffic()
            tree.balance()

        final_nodes = tree.get_stats().total_nodes
        assert final_nodes > initial_nodes

    def test_multiple_simulation_steps(self, default_config):
        """Test running multiple simulation steps."""
        tree = TrafficControlTree(default_config)

        for step in range(10):
            tree.simulate_traffic()
            stats = tree.get_stats()
            assert stats.simulation_step == step + 1

    def test_tree_reset(self, small_tree_config):
        """Test resetting tree to initial state."""
        tree = TrafficControlTree(small_tree_config)

        # Add tokens
        tree.simulate_traffic()
        tree.simulate_traffic()
        tree.balance()

        # Reset
        tree.reset()
        stats = tree.get_stats()

        assert stats.total_tokens == 0
        assert stats.simulation_step == 0
        assert stats.total_nodes == 7  # Back to initial

    def test_leaf_expansion_distributes_tokens(self, small_tree_config):
        """Test that expansion distributes tokens correctly."""
        small_tree_config.tree.token_threshold = 50

        tree = TrafficControlTree(small_tree_config)

        # Manually set high tokens on a leaf
        leaves = tree.get_leaves()
        leaves[0].token_usage = 100

        total_before = tree.get_stats().total_tokens

        # Balance
        tree.balance()

        total_after = tree.get_stats().total_tokens

        # Total tokens should be preserved
        assert total_after == total_before

    def test_stats_consistency(self, default_config):
        """Test that statistics are consistent."""
        tree = TrafficControlTree(default_config)

        for _ in range(5):
            tree.simulate_traffic()
            stats = tree.get_stats()
            leaves = tree.get_leaves()

            # Verify leaf count matches
            assert len(leaves) == stats.total_leaves

            # Verify token sum matches
            leaf_sum = sum(leaf.token_usage for leaf in leaves)
            assert leaf_sum == stats.total_tokens

            # Verify avg calculation
            if leaves:
                expected_avg = leaf_sum / len(leaves)
                assert abs(stats.avg_tokens_per_leaf - expected_avg) < 0.01

