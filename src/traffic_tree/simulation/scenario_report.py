"""
Scenario report generation for BST Agent Management.

Generates formatted reports from scenario results.
"""

from datetime import datetime
from traffic_tree.simulation.scenario_models import ScenarioResult


def generate_scenario_report(results: list[ScenarioResult]) -> str:
    """
    Generate formatted report of all scenario results.

    Args:
        results: List of ScenarioResult objects

    Returns:
        Formatted string report
    """
    lines = [
        "=" * 80,
        "TEN SCENARIO SIMULATION REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 80,
        "",
        "SUMMARY TABLE",
        "-" * 80,
        f"{'#':<3} {'Scenario':<20} {'Init':<6} {'Final':<6} "
        f"{'Expand':<7} {'Tokens':<8} {'Time(ms)':<10}",
        "-" * 80,
    ]

    for result in results:
        lines.append(
            f"{result.scenario_id:<3} {result.scenario_name:<20} "
            f"{result.initial_nodes:<6} {result.final_nodes:<6} "
            f"{result.expansions:<7} {result.total_tokens:<8} "
            f"{result.execution_time_ms:<10.2f}"
        )

    lines.extend(["-" * 80, "", "DETAILED RESULTS", "=" * 80])

    for result in results:
        lines.extend([
            f"\nScenario {result.scenario_id}: {result.scenario_name}",
            "-" * 40,
            f"Description: {result.description}",
            f"Configuration: {result.config_summary}",
            "",
            "Initial State:",
            f"  - Nodes: {result.initial_nodes}",
            f"  - Leaves: {result.initial_leaves}",
            f"  - Depth: {result.initial_depth}",
            "",
            "Final State:",
            f"  - Nodes: {result.final_nodes}",
            f"  - Leaves: {result.final_leaves}",
            f"  - Depth: {result.final_depth}",
            f"  - Total Tokens: {result.total_tokens}",
            "",
            "Metrics:",
            f"  - Steps Run: {result.steps_run}",
            f"  - Expansions: {result.expansions}",
            f"  - Max Tokens/Leaf: {result.max_tokens_on_leaf}",
            f"  - Min Tokens/Leaf: {result.min_tokens_on_leaf}",
            f"  - Avg Tokens/Leaf: {result.avg_tokens_per_leaf:.2f}",
            f"  - Execution Time: {result.execution_time_ms:.2f}ms",
            "",
        ])

    # Analysis section
    lines.extend(["=" * 80, "ANALYSIS", "=" * 80])

    if results:
        max_exp = max(results, key=lambda r: r.expansions)
        min_exp = min(results, key=lambda r: r.expansions)
        max_tok = max(results, key=lambda r: r.total_tokens)
        fastest = min(results, key=lambda r: r.execution_time_ms)

        lines.extend([
            f"\nMost Expansions: {max_exp.scenario_name} ({max_exp.expansions})",
            f"Least Expansions: {min_exp.scenario_name} ({min_exp.expansions})",
            f"Highest Token Load: {max_tok.scenario_name} ({max_tok.total_tokens})",
            f"Fastest Execution: {fastest.scenario_name} ({fastest.execution_time_ms:.2f}ms)",
        ])

    return "\n".join(lines)


def save_report(results: list[ScenarioResult], filepath: str) -> None:
    """Save report to file."""
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(generate_scenario_report(results))
