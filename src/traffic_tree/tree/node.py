"""Node class for binary tree structure.

Implements a tree node with token storage and subtree calculations.

Building Block Contract:
    Setup Data: id, level
    Input Data: token_usage updates
    Output Data: is_leaf, total_tokens, subtree_depth
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Node:
    """A node in the traffic control binary tree.

    Each node represents a traffic control point that can:
    - Store tokens (if leaf)
    - Route to children (if internal)
    - Track its position in the tree

    Attributes:
        id: Unique identifier for the node
        level: Depth level in tree (root = 1)
        token_usage: Current token count (only for leaves)
        left: Left child node
        right: Right child node
        parent: Parent node reference

    Mathematical Properties:
        - Total nodes at level L: 2^(L-1)
        - Total nodes in complete tree of depth D: 2^D - 1
    """

    id: int
    level: int
    token_usage: int = 0
    left: Optional[Node] = field(default=None, repr=False)
    right: Optional[Node] = field(default=None, repr=False)
    parent: Optional[Node] = field(default=None, repr=False)

    @property
    def is_leaf(self) -> bool:
        """Check if node is a leaf (no children).

        Returns:
            True if node has no children
        """
        return self.left is None and self.right is None

    @property
    def is_internal(self) -> bool:
        """Check if node is internal (has children).

        Returns:
            True if node has at least one child
        """
        return not self.is_leaf

    @property
    def total_tokens(self) -> int:
        """Calculate total tokens in this subtree.

        Recursively sums tokens from all descendant leaves.

        Returns:
            Total token count in subtree
        """
        if self.is_leaf:
            return self.token_usage

        left_tokens = self.left.total_tokens if self.left else 0
        right_tokens = self.right.total_tokens if self.right else 0
        return self.token_usage + left_tokens + right_tokens

    @property
    def subtree_depth(self) -> int:
        """Calculate depth of subtree rooted at this node.

        Returns:
            Maximum depth from this node to any leaf
        """
        if self.is_leaf:
            return 1

        left_depth = self.left.subtree_depth if self.left else 0
        right_depth = self.right.subtree_depth if self.right else 0
        return 1 + max(left_depth, right_depth)

    @property
    def child_count(self) -> int:
        """Count number of children."""
        count = 0
        if self.left:
            count += 1
        if self.right:
            count += 1
        return count

    def add_tokens(self, amount: int) -> None:
        """Add tokens to this node.

        Args:
            amount: Number of tokens to add

        Raises:
            ValueError: If amount is negative
        """
        if amount < 0:
            raise ValueError("Token amount cannot be negative")
        self.token_usage += amount

    def reset_tokens(self) -> int:
        """Reset token count and return previous value.

        Returns:
            Previous token count
        """
        previous = self.token_usage
        self.token_usage = 0
        return previous

    def __str__(self) -> str:
        """Human-readable string representation."""
        node_type = "Leaf" if self.is_leaf else "Internal"
        return f"Node({self.id}, {node_type}, tokens={self.token_usage})"

