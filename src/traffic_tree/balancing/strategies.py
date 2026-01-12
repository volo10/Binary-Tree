"""Balancing strategies for token distribution.

Building Block Contract:
    Setup Data: threshold, distribution method
    Input Data: leaf nodes with token counts
    Output Data: balancing decisions (which nodes to expand)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from traffic_tree.tree.node import Node


class BalancingStrategy(ABC):
    """Abstract base for tree balancing strategies."""

    @abstractmethod
    def should_balance(self, leaf: Node) -> bool:
        """Determine if leaf should be expanded.

        Args:
            leaf: Leaf node to evaluate

        Returns:
            True if leaf should be expanded
        """
        pass

    @abstractmethod
    def distribute_tokens(self, tokens: int) -> tuple[int, int]:
        """Distribute tokens between new children.

        Args:
            tokens: Total tokens to distribute

        Returns:
            Tuple of (left_tokens, right_tokens)
        """
        pass


class ThresholdBalancer(BalancingStrategy):
    """Balance based on fixed token threshold.

    Expands leaves when token count exceeds threshold.
    Distributes tokens evenly between children.

    Mathematical Model:
        Balance condition: tokens > threshold
        Distribution: left = tokens // 2, right = tokens - left
    """

    def __init__(self, threshold: int = 100) -> None:
        """Initialize threshold balancer.

        Args:
            threshold: Token count that triggers expansion
        """
        self.threshold = threshold

    def should_balance(self, leaf: Node) -> bool:
        """Check if tokens exceed threshold."""
        return leaf.token_usage > self.threshold

    def distribute_tokens(self, tokens: int) -> tuple[int, int]:
        """Split tokens evenly."""
        left = tokens // 2
        right = tokens - left
        return left, right


class ProportionalBalancer(BalancingStrategy):
    """Balance based on proportion of total tree tokens.

    Expands leaves when their token share exceeds threshold.
    """

    def __init__(
        self,
        proportion_threshold: float = 0.3,
        min_absolute: int = 50,
    ) -> None:
        """Initialize proportional balancer.

        Args:
            proportion_threshold: Max share of total tokens (0-1)
            min_absolute: Minimum absolute threshold
        """
        self.proportion_threshold = proportion_threshold
        self.min_absolute = min_absolute
        self._total_tokens: int = 0

    def set_total_tokens(self, total: int) -> None:
        """Update total token count for proportion calculation."""
        self._total_tokens = total

    def should_balance(self, leaf: Node) -> bool:
        """Check if leaf's proportion exceeds threshold."""
        if self._total_tokens == 0:
            return leaf.token_usage > self.min_absolute

        proportion = leaf.token_usage / self._total_tokens
        return (
            proportion > self.proportion_threshold
            and leaf.token_usage > self.min_absolute
        )

    def distribute_tokens(self, tokens: int) -> tuple[int, int]:
        """Split tokens evenly."""
        left = tokens // 2
        right = tokens - left
        return left, right


class WeightedBalancer(BalancingStrategy):
    """Balance with weighted distribution to children.

    Can distribute tokens unevenly to simulate asymmetric loads.
    """

    def __init__(
        self,
        threshold: int = 100,
        left_weight: float = 0.5,
    ) -> None:
        """Initialize weighted balancer.

        Args:
            threshold: Token threshold for expansion
            left_weight: Proportion for left child (0-1)
        """
        self.threshold = threshold
        self.left_weight = max(0.0, min(1.0, left_weight))

    def should_balance(self, leaf: Node) -> bool:
        """Check if tokens exceed threshold."""
        return leaf.token_usage > self.threshold

    def distribute_tokens(self, tokens: int) -> tuple[int, int]:
        """Distribute tokens according to weights."""
        left = int(tokens * self.left_weight)
        right = tokens - left
        return left, right

