"""Statistics display and token balance visualization.

Building Block Contract:
    Setup Data: VisualizationConfig
    Input Data: TreeStatistics, leaf nodes
    Output Data: Formatted statistics display
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from traffic_tree.tree.node import Node
    from traffic_tree.simulation.traffic_controller import TreeStatistics


class StatsDisplay:
    """Display tree statistics and token distribution."""

    def __init__(self, bar_width: int = 40, threshold: int = 100) -> None:
        """Initialize stats display.

        Args:
            bar_width: Width of progress bars
            threshold: Token threshold for warnings
        """
        self.bar_width = bar_width
        self.threshold = threshold

    def print_stats(self, stats: TreeStatistics) -> None:
        """Print tree statistics."""
        print(self.format_stats(stats))

    def format_stats(self, stats: TreeStatistics) -> str:
        """Format statistics as string."""
        lines = [
            f"📊 Statistics:",
            f"   • Total Nodes: {stats.total_nodes}",
            f"   • Total Leaves: {stats.total_leaves}",
            f"   • Total Tokens: {stats.total_tokens}",
            f"   • Avg Tokens/Leaf: {stats.avg_tokens_per_leaf:.2f}",
            f"   • Max Tokens: {stats.max_tokens}",
            f"   • Min Tokens: {stats.min_tokens}",
            f"   • Tree Depth: {stats.tree_depth}",
            f"   • Simulation Step: {stats.simulation_step}",
        ]
        return "\n".join(lines)

    def print_balance_visualization(self, leaves: list[Node]) -> None:
        """Print token balance bar chart."""
        print(self.format_balance_visualization(leaves))

    def format_balance_visualization(self, leaves: list[Node]) -> str:
        """Format balance visualization as string."""
        if not leaves:
            return "No leaves to display"

        max_tokens = max(leaf.token_usage for leaf in leaves)
        if max_tokens == 0:
            max_tokens = 1

        lines = [
            "",
            "📊 Token Distribution Across Leaves:",
            "=" * 60,
        ]

        for leaf in sorted(leaves, key=lambda x: x.id):
            bar_length = int((leaf.token_usage / max_tokens) * self.bar_width)
            bar = "█" * bar_length + "░" * (self.bar_width - bar_length)
            warning = "⚠️ " if leaf.token_usage > self.threshold else "  "
            lines.append(
                f"{warning}Node {leaf.id:3d}: [{bar}] {leaf.token_usage:4d} tokens"
            )

        lines.append("=" * 60)
        return "\n".join(lines)

    def print_summary(
        self,
        stats: TreeStatistics,
        leaves: list[Node],
    ) -> None:
        """Print combined statistics and balance visualization."""
        print(self.format_stats(stats))
        print(self.format_balance_visualization(leaves))

