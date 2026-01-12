"""Tree traversal algorithms.

Provides various traversal strategies as standalone functions.
"""

from __future__ import annotations

from collections import deque
from typing import Iterator

from traffic_tree.tree.node import Node


def traverse_preorder(node: Node | None) -> Iterator[Node]:
    """Traverse tree in preorder (root, left, right).

    Args:
        node: Starting node

    Yields:
        Nodes in preorder sequence
    """
    if node is None:
        return
    yield node
    yield from traverse_preorder(node.left)
    yield from traverse_preorder(node.right)


def traverse_inorder(node: Node | None) -> Iterator[Node]:
    """Traverse tree inorder (left, root, right).

    Args:
        node: Starting node

    Yields:
        Nodes in inorder sequence
    """
    if node is None:
        return
    yield from traverse_inorder(node.left)
    yield node
    yield from traverse_inorder(node.right)


def traverse_postorder(node: Node | None) -> Iterator[Node]:
    """Traverse tree in postorder (left, right, root).

    Args:
        node: Starting node

    Yields:
        Nodes in postorder sequence
    """
    if node is None:
        return
    yield from traverse_postorder(node.left)
    yield from traverse_postorder(node.right)
    yield node


def traverse_level_order(root: Node | None) -> Iterator[Node]:
    """Traverse tree level by level (breadth-first).

    Args:
        root: Root node

    Yields:
        Nodes level by level, left to right
    """
    if root is None:
        return

    queue: deque[Node] = deque([root])

    while queue:
        node = queue.popleft()
        yield node
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)


def get_leaves(root: Node | None) -> list[Node]:
    """Get all leaf nodes.

    Args:
        root: Root node

    Returns:
        List of leaf nodes
    """
    if root is None:
        return []
    return [node for node in traverse_preorder(root) if node.is_leaf]


def get_all_nodes(root: Node | None) -> list[Node]:
    """Get all nodes in tree.

    Args:
        root: Root node

    Returns:
        List of all nodes
    """
    if root is None:
        return []
    return list(traverse_preorder(root))


def get_nodes_at_level(root: Node | None, level: int) -> list[Node]:
    """Get all nodes at a specific level.

    Args:
        root: Root node
        level: Target level (1 = root)

    Returns:
        List of nodes at specified level
    """
    if root is None:
        return []
    return [node for node in traverse_preorder(root) if node.level == level]

