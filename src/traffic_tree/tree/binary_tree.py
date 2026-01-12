"""Binary tree structure and operations.

Implements the core binary tree with construction and traversal methods.

Building Block Contract:
    Setup Data: TreeConfig (levels, thresholds)
    Input Data: None (builds from config)
    Output Data: Tree structure with root node
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Iterator, Optional

from traffic_tree.tree.node import Node

if TYPE_CHECKING:
    from traffic_tree.core.config import TreeConfig


class BinaryTree:
    """Binary tree data structure with node management.

    Provides methods for building, traversing, and querying the tree.
    Designed as an independent building block.

    Attributes:
        root: Root node of the tree
        node_counter: Counter for generating unique node IDs
    """

    def __init__(self) -> None:
        """Initialize empty binary tree."""
        self.root: Optional[Node] = None
        self.node_counter: int = 0

    def build(self, levels: int) -> BinaryTree:
        """Build a complete binary tree with specified levels.

        Args:
            levels: Number of tree levels (1 = just root)

        Returns:
            Self for method chaining
        """
        self.node_counter = 0
        self.root = self._build_recursive(levels, parent=None, current_level=1)
        return self

    def _build_recursive(
        self,
        remaining_levels: int,
        parent: Node | None,
        current_level: int,
    ) -> Node | None:
        """Recursively build tree nodes."""
        if remaining_levels <= 0:
            return None

        self.node_counter += 1
        node = Node(id=self.node_counter, level=current_level, parent=parent)

        if remaining_levels > 1:
            node.left = self._build_recursive(
                remaining_levels - 1, node, current_level + 1
            )
            node.right = self._build_recursive(
                remaining_levels - 1, node, current_level + 1
            )

        return node

    def get_leaves(self) -> list[Node]:
        """Get all leaf nodes in the tree.

        Returns:
            List of leaf nodes
        """
        if self.root is None:
            return []
        return list(self._iter_leaves(self.root))

    def _iter_leaves(self, node: Node) -> Iterator[Node]:
        """Iterate over leaf nodes."""
        if node.is_leaf:
            yield node
        else:
            if node.left:
                yield from self._iter_leaves(node.left)
            if node.right:
                yield from self._iter_leaves(node.right)

    def get_all_nodes(self) -> list[Node]:
        """Get all nodes in the tree (preorder traversal).

        Returns:
            List of all nodes
        """
        if self.root is None:
            return []
        return list(self._iter_preorder(self.root))

    def _iter_preorder(self, node: Node) -> Iterator[Node]:
        """Iterate in preorder (root, left, right)."""
        yield node
        if node.left:
            yield from self._iter_preorder(node.left)
        if node.right:
            yield from self._iter_preorder(node.right)

    @property
    def depth(self) -> int:
        """Get maximum depth of tree."""
        return self.root.subtree_depth if self.root else 0

    @property
    def node_count(self) -> int:
        """Get total number of nodes."""
        return len(self.get_all_nodes())

    @property
    def leaf_count(self) -> int:
        """Get number of leaf nodes."""
        return len(self.get_leaves())

    def add_children(self, node: Node) -> tuple[Node, Node]:
        """Add two children to a leaf node.

        Args:
            node: Leaf node to expand

        Returns:
            Tuple of (left_child, right_child)

        Raises:
            ValueError: If node already has children
        """
        if not node.is_leaf:
            raise ValueError(f"Node {node.id} already has children")

        self.node_counter += 1
        left_child = Node(id=self.node_counter, level=node.level + 1, parent=node)

        self.node_counter += 1
        right_child = Node(id=self.node_counter, level=node.level + 1, parent=node)

        node.left = left_child
        node.right = right_child

        return left_child, right_child

