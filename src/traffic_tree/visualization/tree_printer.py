"""Tree visualization and printing utilities.

Building Block Contract:
    Setup Data: VisualizationConfig
    Input Data: Tree root node
    Output Data: Formatted string representation
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from traffic_tree.tree.node import Node
    from traffic_tree.core.config import VisualizationConfig


class TreePrinter:
    """Prints tree structure with visual formatting.

    Supports colored output and various display modes.
    """

    # Color codes for terminal output
    COLORS = {
        "green": "\033[92m",
        "yellow": "\033[93m",
        "red": "\033[91m",
        "blue": "\033[94m",
        "reset": "\033[0m",
    }

    ICONS = {
        "tree": "🌳",
        "leaf_low": "🟢",
        "leaf_medium": "🟡",
        "leaf_high": "🔴",
        "internal": "🔀",
        "branch": "├── ",
        "last_branch": "└── ",
        "vertical": "│   ",
        "space": "    ",
    }

    def __init__(
        self,
        use_colors: bool = True,
        token_threshold: int = 100,
    ) -> None:
        """Initialize tree printer.

        Args:
            use_colors: Whether to use colored output
            token_threshold: Threshold for coloring leaves
        """
        self.use_colors = use_colors
        self.token_threshold = token_threshold

    def print_tree(self, root: Node | None) -> None:
        """Print tree to stdout."""
        print(self.format_tree(root))

    def format_tree(self, root: Node | None) -> str:
        """Format tree as string.

        Args:
            root: Root node to print from

        Returns:
            Formatted tree string
        """
        if root is None:
            return "Empty tree"

        lines: list[str] = []
        self._format_node(root, lines, "", True, True)
        return "\n".join(lines)

    def _format_node(
        self,
        node: Node,
        lines: list[str],
        prefix: str,
        is_left: bool,
        is_root: bool,
    ) -> None:
        """Recursively format a node and its children."""
        # Format node string
        node_str = self._format_node_label(node)

        # Add to output
        if is_root:
            lines.append(f"{self.ICONS['tree']} {node_str}")
        else:
            connector = self.ICONS["branch"] if is_left else self.ICONS["last_branch"]
            lines.append(f"{prefix}{connector}{node_str}")

        # Prepare prefix for children
        if is_root:
            child_prefix = ""
        else:
            child_prefix = prefix + (
                self.ICONS["vertical"] if is_left else self.ICONS["space"]
            )

        # Process children
        children = []
        if node.left:
            children.append((node.left, True))
        if node.right:
            children.append((node.right, False))

        for i, (child, child_is_left) in enumerate(children):
            is_last = i == len(children) - 1
            self._format_node(child, lines, child_prefix, not is_last, False)

    def _format_node_label(self, node: Node) -> str:
        """Format label for a single node."""
        if node.is_leaf:
            icon = self._get_leaf_icon(node.token_usage)
            return f"{icon} Node {node.id} [Tokens: {node.token_usage}]"
        else:
            return f"{self.ICONS['internal']} Node {node.id} [Total: {node.total_tokens}]"

    def _get_leaf_icon(self, tokens: int) -> str:
        """Get appropriate icon based on token level."""
        if tokens > self.token_threshold * 0.8:
            return self.ICONS["leaf_high"]
        elif tokens > self.token_threshold * 0.5:
            return self.ICONS["leaf_medium"]
        return self.ICONS["leaf_low"]

