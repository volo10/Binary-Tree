"""
Tree Map Visualization for BST Agent Management

Generates visual tree maps showing:
- Node structure and hierarchy
- Token distribution (color-coded)
- Agent assignments
- Load levels
"""

from __future__ import annotations

from typing import Optional, TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from traffic_tree.tree.node import Node


@dataclass
class TreeMapConfig:
    """Configuration for tree map visualization."""
    show_tokens: bool = True
    show_ids: bool = True
    show_levels: bool = False
    color_by_load: bool = True
    threshold: int = 100
    width: int = 80


class TreeMapGenerator:
    """
    Generates ASCII and text-based tree maps.

    Features:
    - Hierarchical visualization
    - Color-coded load levels
    - Statistics overlays
    - Export to text/markdown
    """

    def __init__(self, config: Optional[TreeMapConfig] = None):
        """Initialize tree map generator."""
        self.config = config or TreeMapConfig()

    def generate_map(self, root: Node, assignments: Optional[dict] = None) -> str:
        """
        Generate complete tree map visualization.

        Args:
            root: Root node of tree
            assignments: Optional agent assignments {node_id: agent_id}

        Returns:
            Formatted string tree map
        """
        lines = []
        lines.append(self._generate_header(root))
        lines.append("")
        lines.append(self._generate_tree_structure(root, assignments))
        lines.append("")
        lines.append(self._generate_level_summary(root))
        lines.append("")
        lines.append(self._generate_statistics(root))

        return "\n".join(lines)

    def _generate_header(self, root: Node) -> str:
        """Generate map header."""
        depth = root.subtree_depth if root else 0
        total = self._count_nodes(root)
        leaves = self._count_leaves(root)

        return (
            f"{'=' * self.config.width}\n"
            f"BST TREE MAP\n"
            f"{'=' * self.config.width}\n"
            f"Levels: {depth} | Nodes: {total} | Leaves: {leaves}\n"
            f"Threshold: {self.config.threshold}"
        )

    def _generate_tree_structure(
        self,
        node: Optional[Node],
        assignments: Optional[dict],
        prefix: str = "",
        is_left: bool = True,
        is_root: bool = True,
    ) -> str:
        """Generate tree structure visualization."""
        if node is None:
            return ""

        lines = []

        # Node representation
        node_str = self._format_node(node, assignments)

        if is_root:
            lines.append(f"{'🌳'} {node_str}")
        else:
            connector = "├── " if is_left else "└── "
            lines.append(f"{prefix}{connector}{node_str}")

        # Child prefix
        if is_root:
            child_prefix = ""
        else:
            child_prefix = prefix + ("│   " if is_left else "    ")

        # Process children
        if node.left:
            lines.append(self._generate_tree_structure(
                node.left, assignments, child_prefix, True, False
            ))
        if node.right:
            lines.append(self._generate_tree_structure(
                node.right, assignments, child_prefix, False, False
            ))

        return "\n".join(filter(None, lines))

    def _format_node(self, node: Node, assignments: Optional[dict]) -> str:
        """Format single node for display."""
        parts = []

        # Load indicator
        if node.is_leaf:
            if node.token_usage > self.config.threshold:
                icon = "🔴"  # Overloaded
            elif node.token_usage > self.config.threshold * 0.7:
                icon = "🟡"  # Warning
            elif node.token_usage > self.config.threshold * 0.3:
                icon = "🟢"  # Normal
            else:
                icon = "⚪"  # Low
        else:
            icon = "🔀"  # Internal node

        parts.append(icon)

        # Node ID
        if self.config.show_ids:
            parts.append(f"N{node.id:02d}")

        # Level
        if self.config.show_levels:
            parts.append(f"L{node.level}")

        # Tokens
        if self.config.show_tokens:
            if node.is_leaf:
                parts.append(f"[{node.token_usage:3d}]")
            else:
                parts.append(f"[Σ{node.total_tokens:4d}]")

        # Agent assignment
        if assignments and node.id in assignments:
            parts.append(f"→A{assignments[node.id]}")

        return " ".join(parts)

    def _generate_level_summary(self, root: Node) -> str:
        """Generate per-level summary."""
        if root is None:
            return ""

        levels = {}
        self._collect_by_level(root, levels)

        lines = ["LEVEL SUMMARY", "-" * 40]
        lines.append("Level | Nodes | Leaves | Tokens | Avg")
        lines.append("-" * 40)

        for level in sorted(levels.keys()):
            nodes = levels[level]
            leaves = [n for n in nodes if n.is_leaf]
            tokens = sum(n.token_usage for n in leaves)
            avg = tokens / len(leaves) if leaves else 0

            lines.append(
                f"  {level}   |  {len(nodes):3d}  |  {len(leaves):3d}   | "
                f"{tokens:5d}  | {avg:5.1f}"
            )

        return "\n".join(lines)

    def _generate_statistics(self, root: Node) -> str:
        """Generate statistics section."""
        if root is None:
            return ""

        leaves = self._get_leaves(root)
        tokens = [leaf.token_usage for leaf in leaves]

        if not tokens:
            return "No leaves in tree"

        lines = ["STATISTICS", "-" * 40]
        lines.append(f"Total Tokens:    {sum(tokens):,}")
        lines.append(f"Average/Leaf:    {sum(tokens)/len(tokens):.2f}")
        lines.append(f"Max Tokens:      {max(tokens)}")
        lines.append(f"Min Tokens:      {min(tokens)}")
        lines.append(f"Overloaded:      {sum(1 for t in tokens if t > self.config.threshold)}")

        # Distribution histogram
        lines.append("")
        lines.append("TOKEN DISTRIBUTION")
        lines.append(self._generate_histogram(tokens))

        return "\n".join(lines)

    def _generate_histogram(self, values: list[int], bins: int = 5) -> str:
        """Generate ASCII histogram."""
        if not values:
            return ""

        max_val = max(values) or 1
        bin_size = max(1, max_val // bins)

        buckets = [0] * bins
        for v in values:
            idx = min(v // bin_size, bins - 1)
            buckets[idx] += 1

        max_count = max(buckets) or 1
        lines = []

        for i, count in enumerate(buckets):
            start = i * bin_size
            end = start + bin_size - 1
            bar_len = int((count / max_count) * 30)
            bar = "█" * bar_len + "░" * (30 - bar_len)
            lines.append(f"{start:4d}-{end:4d} |{bar}| {count}")

        return "\n".join(lines)

    def _collect_by_level(self, node: Node, levels: dict) -> None:
        """Collect nodes by level."""
        if node is None:
            return

        if node.level not in levels:
            levels[node.level] = []
        levels[node.level].append(node)

        if node.left:
            self._collect_by_level(node.left, levels)
        if node.right:
            self._collect_by_level(node.right, levels)

    def _count_nodes(self, node: Optional[Node]) -> int:
        """Count total nodes."""
        if node is None:
            return 0
        return 1 + self._count_nodes(node.left) + self._count_nodes(node.right)

    def _count_leaves(self, node: Optional[Node]) -> int:
        """Count leaf nodes."""
        if node is None:
            return 0
        if node.is_leaf:
            return 1
        return self._count_leaves(node.left) + self._count_leaves(node.right)

    def _get_leaves(self, node: Optional[Node]) -> list[Node]:
        """Get all leaf nodes."""
        if node is None:
            return []
        if node.is_leaf:
            return [node]
        return self._get_leaves(node.left) + self._get_leaves(node.right)

    def generate_compact_map(self, root: Node) -> str:
        """
        Generate compact tree map (just structure).

        Useful for large trees.
        """
        lines = []
        self._generate_compact_level(root, lines, 0)
        return "\n".join(lines)

    def _generate_compact_level(
        self,
        node: Optional[Node],
        lines: list,
        level: int,
    ) -> None:
        """Generate compact representation level by level."""
        if node is None:
            return

        # Ensure we have enough lines
        while len(lines) <= level:
            lines.append("")

        # Add node to level
        if node.is_leaf:
            symbol = "●" if node.token_usage > self.config.threshold else "○"
        else:
            symbol = "◆"

        lines[level] += f" {symbol}{node.id:02d} "

        # Process children
        if node.left:
            self._generate_compact_level(node.left, lines, level + 1)
        if node.right:
            self._generate_compact_level(node.right, lines, level + 1)

    def export_markdown(self, root: Node, filepath: str) -> None:
        """Export tree map to markdown file."""
        content = [
            "# BST Tree Map",
            "",
            "```",
            self.generate_map(root),
            "```",
            "",
            "## Legend",
            "- 🔴 Overloaded (> threshold)",
            "- 🟡 Warning (> 70% threshold)",
            "- 🟢 Normal (> 30% threshold)",
            "- ⚪ Low (< 30% threshold)",
            "- 🔀 Internal node",
        ]

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(content))


def generate_tree_map(root: Node, threshold: int = 100) -> str:
    """
    Convenience function to generate tree map.

    Args:
        root: Root node of tree
        threshold: Token threshold for coloring

    Returns:
        Formatted tree map string
    """
    config = TreeMapConfig(threshold=threshold)
    generator = TreeMapGenerator(config)
    return generator.generate_map(root)


if __name__ == "__main__":
    # Demo with sample tree
    from traffic_tree.tree.binary_tree import BinaryTree
    import random

    tree = BinaryTree()
    tree.build(levels=4)

    # Add random tokens
    for leaf in tree.get_leaves():
        leaf.token_usage = random.randint(20, 150)

    print(generate_tree_map(tree.root, threshold=100))
