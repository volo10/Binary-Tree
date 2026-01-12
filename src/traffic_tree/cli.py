"""Command-line interface for Traffic Tree simulation.

Provides CLI commands for running simulations and interactive mode.
"""

from __future__ import annotations

import argparse
import sys
import time


def main() -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Traffic Tree - Self-Balancing Binary Tree Simulation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  traffic-tree simulate --steps 10 --threshold 100
  traffic-tree interactive
  traffic-tree simulate --config configs/default.yaml
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Simulate command
    sim_parser = subparsers.add_parser("simulate", help="Run simulation")
    sim_parser.add_argument(
        "--steps", "-s", type=int, default=10, help="Number of simulation steps"
    )
    sim_parser.add_argument(
        "--levels", "-l", type=int, default=4, help="Initial tree levels"
    )
    sim_parser.add_argument(
        "--threshold", "-t", type=int, default=100, help="Token threshold"
    )
    sim_parser.add_argument(
        "--delay", "-d", type=float, default=0.3, help="Delay between steps"
    )
    sim_parser.add_argument(
        "--no-balance", action="store_true", help="Disable auto-balancing"
    )
    sim_parser.add_argument("--config", "-c", type=str, help="Config file path")

    # Interactive command
    int_parser = subparsers.add_parser("interactive", help="Interactive mode")
    int_parser.add_argument(
        "--levels", "-l", type=int, default=4, help="Initial tree levels"
    )
    int_parser.add_argument(
        "--threshold", "-t", type=int, default=100, help="Token threshold"
    )

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "simulate":
        return simulate(args)
    elif args.command == "interactive":
        return interactive(args)

    return 0


def simulate(args: argparse.Namespace | None = None) -> int:
    """Run automated simulation."""
    from traffic_tree.core.config import Config
    from traffic_tree.simulation.traffic_controller import TrafficControlTree
    from traffic_tree.visualization.tree_printer import TreePrinter
    from traffic_tree.visualization.stats_display import StatsDisplay

    if args is None:
        args = argparse.Namespace(
            steps=10, levels=4, threshold=100, delay=0.3, no_balance=False, config=None
        )

    # Load or create config
    if args.config:
        config = Config.from_yaml(args.config)
    else:
        config = Config.default()
        config.tree.initial_levels = args.levels
        config.tree.token_threshold = args.threshold

    print("🚦 Traffic Control Binary Tree Simulation")
    print("=" * 60)

    tree = TrafficControlTree(config)
    printer = TreePrinter(token_threshold=config.tree.token_threshold)
    stats_display = StatsDisplay(threshold=config.tree.token_threshold)

    print(f"\n📌 Initial Tree ({args.levels} levels):")
    printer.print_tree(tree.root)

    stats = tree.get_stats()
    print(f"\n📈 Initial: {stats.total_nodes} nodes, {stats.total_leaves} leaves")

    print(f"\n🔄 Running {args.steps} steps...")
    print("-" * 60)

    auto_balance = not args.no_balance

    for step in range(1, args.steps + 1):
        print(f"\n⏱️  Step {step}:")

        tree.simulate_traffic()
        stats_display.print_balance_visualization(tree.get_leaves())

        if auto_balance:
            balanced = tree.balance()
            if balanced:
                print("\n⚖️  Tree rebalanced!")
                printer.print_tree(tree.root)

        stats = tree.get_stats()
        print(
            f"\n📊 Nodes={stats.total_nodes}, Leaves={stats.total_leaves}, "
            f"Tokens={stats.total_tokens}, Depth={stats.tree_depth}"
        )

        if args.delay > 0 and step < args.steps:
            time.sleep(args.delay)

    print("\n" + "=" * 60)
    print("🏁 Simulation Complete!")
    print("\n📌 Final Tree:")
    printer.print_tree(tree.root)
    stats_display.print_stats(tree.get_stats())

    return 0


def interactive(args: argparse.Namespace | None = None) -> int:
    """Run interactive mode."""
    from traffic_tree.core.config import Config
    from traffic_tree.simulation.traffic_controller import TrafficControlTree
    from traffic_tree.visualization.tree_printer import TreePrinter
    from traffic_tree.visualization.stats_display import StatsDisplay

    if args is None:
        args = argparse.Namespace(levels=4, threshold=100)

    config = Config.default()
    config.tree.initial_levels = args.levels
    config.tree.token_threshold = args.threshold

    tree = TrafficControlTree(config)
    printer = TreePrinter(token_threshold=args.threshold)
    stats_display = StatsDisplay(threshold=args.threshold)

    print("🚦 Traffic Tree - Interactive Mode")
    print("=" * 60)

    while True:
        print("\n📋 Commands:")
        print("  [s] - Simulate traffic step")
        print("  [b] - Balance tree")
        print("  [p] - Print tree")
        print("  [v] - Visualize token distribution")
        print("  [t] - Show statistics")
        print("  [r] - Reset tree")
        print("  [q] - Quit")

        try:
            choice = input("\nCommand: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Goodbye!")
            break

        if choice == "s":
            tree.simulate_traffic()
            print("✅ Traffic simulated")
            stats_display.print_balance_visualization(tree.get_leaves())
        elif choice == "b":
            balanced = tree.balance()
            print("✅ Balanced" if balanced else "ℹ️  No balancing needed")
            printer.print_tree(tree.root)
        elif choice == "p":
            printer.print_tree(tree.root)
        elif choice == "v":
            stats_display.print_balance_visualization(tree.get_leaves())
        elif choice == "t":
            stats_display.print_stats(tree.get_stats())
        elif choice == "r":
            tree.reset()
            print("✅ Tree reset")
        elif choice == "q":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Unknown command")

    return 0


if __name__ == "__main__":
    sys.exit(main())

