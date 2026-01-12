"""Main traffic control tree simulation.

Integrates tree structure, token generation, and balancing.

Building Block Contract:
    Setup Data: Config
    Input Data: Simulation commands (simulate, balance)
    Output Data: Tree state, statistics
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Optional

from traffic_tree.tree.binary_tree import BinaryTree
from traffic_tree.tree.node import Node
from traffic_tree.simulation.token_generator import UniformTokenGenerator

if TYPE_CHECKING:
    from traffic_tree.core.config import Config
    from traffic_tree.simulation.token_generator import TokenGenerator


@dataclass
class TreeStatistics:
    """Statistics about current tree state."""

    total_nodes: int
    total_leaves: int
    total_tokens: int
    avg_tokens_per_leaf: float
    max_tokens: int
    min_tokens: int
    tree_depth: int
    simulation_step: int


class TrafficControlTree:
    """Self-balancing binary tree for traffic control simulation.

    Main orchestrator that combines:
    - Binary tree structure
    - Token generation
    - Load balancing

    Example:
        >>> tree = TrafficControlTree(Config.default())
        >>> tree.simulate_traffic()
        >>> tree.balance()
        >>> stats = tree.get_stats()
    """

    def __init__(self, config: Config) -> None:
        """Initialize traffic control tree.

        Args:
            config: Configuration object
        """
        self.config = config
        self._tree = BinaryTree()
        self._tree.build(config.tree.initial_levels)
        self._token_generator: TokenGenerator = UniformTokenGenerator.from_config(
            config.simulation
        )
        self._simulation_step = 0

    @property
    def root(self) -> Optional[Node]:
        """Get root node."""
        return self._tree.root

    @property
    def token_threshold(self) -> int:
        """Get token threshold for balancing."""
        return self.config.tree.token_threshold

    def simulate_traffic(self) -> None:
        """Simulate one step of traffic.

        Adds random tokens to each leaf node.
        """
        self._simulation_step += 1
        leaves = self._tree.get_leaves()

        for leaf in leaves:
            tokens = self._token_generator.generate()
            leaf.add_tokens(tokens)

    def balance(self) -> bool:
        """Balance tree by expanding overloaded leaves.

        Returns:
            True if any balancing occurred
        """
        leaves = self._tree.get_leaves()
        balanced = False

        for leaf in leaves:
            if leaf.token_usage > self.token_threshold:
                self._expand_leaf(leaf)
                balanced = True

        return balanced

    def _expand_leaf(self, leaf: Node) -> None:
        """Expand leaf into internal node with two children."""
        tokens_to_distribute = leaf.reset_tokens()
        left_tokens = tokens_to_distribute // 2
        right_tokens = tokens_to_distribute - left_tokens

        left_child, right_child = self._tree.add_children(leaf)
        left_child.add_tokens(left_tokens)
        right_child.add_tokens(right_tokens)

    def get_stats(self) -> TreeStatistics:
        """Get current tree statistics."""
        leaves = self._tree.get_leaves()
        all_nodes = self._tree.get_all_nodes()

        if not leaves:
            return TreeStatistics(
                total_nodes=0,
                total_leaves=0,
                total_tokens=0,
                avg_tokens_per_leaf=0.0,
                max_tokens=0,
                min_tokens=0,
                tree_depth=0,
                simulation_step=self._simulation_step,
            )

        leaf_tokens = [leaf.token_usage for leaf in leaves]

        return TreeStatistics(
            total_nodes=len(all_nodes),
            total_leaves=len(leaves),
            total_tokens=sum(leaf_tokens),
            avg_tokens_per_leaf=sum(leaf_tokens) / len(leaves),
            max_tokens=max(leaf_tokens),
            min_tokens=min(leaf_tokens),
            tree_depth=self._tree.depth,
            simulation_step=self._simulation_step,
        )

    def get_leaves(self) -> list[Node]:
        """Get all leaf nodes."""
        return self._tree.get_leaves()

    def get_all_nodes(self) -> list[Node]:
        """Get all nodes."""
        return self._tree.get_all_nodes()

    def reset(self) -> None:
        """Reset tree to initial state."""
        self._tree = BinaryTree()
        self._tree.build(self.config.tree.initial_levels)
        self._simulation_step = 0

