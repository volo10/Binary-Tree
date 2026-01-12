"""Unit tests for balancing strategies."""

import pytest
from traffic_tree.tree.node import Node
from traffic_tree.balancing.strategies import (
    ThresholdBalancer,
    ProportionalBalancer,
    WeightedBalancer,
)


class TestThresholdBalancer:
    """Tests for ThresholdBalancer."""

    def test_should_balance_below_threshold(self):
        """Test node below threshold doesn't balance."""
        balancer = ThresholdBalancer(threshold=100)
        node = Node(id=1, level=1, token_usage=50)
        assert balancer.should_balance(node) is False

    def test_should_balance_above_threshold(self):
        """Test node above threshold should balance."""
        balancer = ThresholdBalancer(threshold=100)
        node = Node(id=1, level=1, token_usage=150)
        assert balancer.should_balance(node) is True

    def test_should_balance_at_threshold(self):
        """Test node at exactly threshold doesn't balance."""
        balancer = ThresholdBalancer(threshold=100)
        node = Node(id=1, level=1, token_usage=100)
        assert balancer.should_balance(node) is False

    def test_distribute_tokens_even(self):
        """Test even token distribution."""
        balancer = ThresholdBalancer()
        left, right = balancer.distribute_tokens(100)
        assert left == 50
        assert right == 50

    def test_distribute_tokens_odd(self):
        """Test odd token distribution."""
        balancer = ThresholdBalancer()
        left, right = balancer.distribute_tokens(101)
        assert left == 50
        assert right == 51
        assert left + right == 101


class TestProportionalBalancer:
    """Tests for ProportionalBalancer."""

    def test_should_balance_below_proportion(self):
        """Test node below proportion threshold."""
        balancer = ProportionalBalancer(proportion_threshold=0.3, min_absolute=10)
        balancer.set_total_tokens(1000)
        node = Node(id=1, level=1, token_usage=100)  # 10% of total
        assert balancer.should_balance(node) is False

    def test_should_balance_above_proportion(self):
        """Test node above proportion threshold."""
        balancer = ProportionalBalancer(proportion_threshold=0.3, min_absolute=10)
        balancer.set_total_tokens(100)
        node = Node(id=1, level=1, token_usage=50)  # 50% of total
        assert balancer.should_balance(node) is True

    def test_should_balance_respects_min_absolute(self):
        """Test min absolute threshold is respected."""
        balancer = ProportionalBalancer(proportion_threshold=0.3, min_absolute=100)
        balancer.set_total_tokens(100)
        node = Node(id=1, level=1, token_usage=50)  # 50% but below min_absolute
        assert balancer.should_balance(node) is False

    def test_zero_total_tokens(self):
        """Test behavior with zero total tokens."""
        balancer = ProportionalBalancer(min_absolute=50)
        balancer.set_total_tokens(0)
        node = Node(id=1, level=1, token_usage=60)
        assert balancer.should_balance(node) is True


class TestWeightedBalancer:
    """Tests for WeightedBalancer."""

    def test_distribute_tokens_half(self):
        """Test 50/50 distribution."""
        balancer = WeightedBalancer(left_weight=0.5)
        left, right = balancer.distribute_tokens(100)
        assert left == 50
        assert right == 50

    def test_distribute_tokens_weighted(self):
        """Test weighted distribution."""
        balancer = WeightedBalancer(left_weight=0.7)
        left, right = balancer.distribute_tokens(100)
        assert left == 70
        assert right == 30

    def test_distribute_tokens_clamps_weight(self):
        """Test weight is clamped to [0, 1]."""
        balancer = WeightedBalancer(left_weight=1.5)  # Should clamp to 1.0
        left, right = balancer.distribute_tokens(100)
        assert left == 100
        assert right == 0

