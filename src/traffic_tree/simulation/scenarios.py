"""
Ten Scenario Simulations for BST Agent Management.

Implements the 10 required scenarios from HW10 Chapter 9.
Main runner module - delegates to submodules for models/definitions/reports.
"""

from __future__ import annotations

import random
import time

from traffic_tree.simulation.scenario_models import ScenarioResult, ScenarioConfig
from traffic_tree.simulation.scenario_definitions import get_scenario_definitions
from traffic_tree.simulation.scenario_report import generate_scenario_report, save_report
from traffic_tree.simulation.traffic_controller import TrafficControlTree
from traffic_tree.core.config import Config, TreeConfig, SimulationConfig


class ScenarioRunner:
    """
    Runs the 10 required simulation scenarios.

    Each scenario tests different aspects of the BST traffic management:
    - Load handling
    - Expansion behavior
    - Resource constraints
    - Scalability
    """

    def __init__(self, verbose: bool = True):
        """Initialize scenario runner."""
        self.verbose = verbose
        self.results: list[ScenarioResult] = []

    def _log(self, message: str) -> None:
        """Log message if verbose mode."""
        if self.verbose:
            print(message)

    def _create_config(self, scenario: ScenarioConfig) -> Config:
        """Create Config object from scenario configuration."""
        tree_config = TreeConfig(
            initial_levels=scenario.initial_levels,
            token_threshold=scenario.token_threshold,
        )
        sim_config = SimulationConfig(
            min_tokens_per_step=scenario.min_tokens_per_step,
            max_tokens_per_step=scenario.max_tokens_per_step,
            auto_balance=True,
        )
        return Config(tree=tree_config, simulation=sim_config)

    def run_scenario(self, scenario: ScenarioConfig) -> ScenarioResult:
        """Run a single scenario and return results."""
        if scenario.random_seed is not None:
            random.seed(scenario.random_seed)

        config = self._create_config(scenario)
        tree = TrafficControlTree(config)
        initial_stats = tree.get_stats()

        start_time = time.time()
        expansions = 0

        for _ in range(scenario.simulation_steps):
            tree.simulate_traffic()
            nodes_before = tree.get_stats().total_nodes
            tree.balance()
            nodes_after = tree.get_stats().total_nodes
            if nodes_after > nodes_before:
                expansions += (nodes_after - nodes_before) // 2

        execution_time = (time.time() - start_time) * 1000
        final_stats = tree.get_stats()

        result = ScenarioResult(
            scenario_name=scenario.name,
            scenario_id=len(self.results) + 1,
            description=scenario.description,
            initial_nodes=initial_stats.total_nodes,
            initial_leaves=initial_stats.total_leaves,
            initial_depth=initial_stats.tree_depth,
            final_nodes=final_stats.total_nodes,
            final_leaves=final_stats.total_leaves,
            final_depth=final_stats.tree_depth,
            total_tokens=final_stats.total_tokens,
            steps_run=scenario.simulation_steps,
            expansions=expansions,
            max_tokens_on_leaf=final_stats.max_tokens,
            min_tokens_on_leaf=final_stats.min_tokens,
            avg_tokens_per_leaf=final_stats.avg_tokens_per_leaf,
            execution_time_ms=execution_time,
            config_summary={
                "levels": scenario.initial_levels,
                "threshold": scenario.token_threshold,
                "token_range": f"{scenario.min_tokens_per_step}-{scenario.max_tokens_per_step}",
                "steps": scenario.simulation_steps,
            }
        )
        self.results.append(result)
        return result

    def run_all_scenarios(self) -> list[ScenarioResult]:
        """Run all 10 required scenarios."""
        scenarios = self.get_scenario_definitions()

        self._log("=" * 70)
        self._log("RUNNING 10 SCENARIO SIMULATIONS")
        self._log("=" * 70)

        for i, scenario in enumerate(scenarios, 1):
            self._log(f"\n[{i}/10] Running: {scenario.name}")
            self._log(f"       {scenario.description}")
            result = self.run_scenario(scenario)
            self._log(f"       Nodes: {result.initial_nodes} -> {result.final_nodes}")
            self._log(f"       Expansions: {result.expansions}")
            self._log(f"       Time: {result.execution_time_ms:.2f}ms")

        self._log("\n" + "=" * 70)
        self._log("ALL SCENARIOS COMPLETED")
        self._log("=" * 70)
        return self.results

    def get_scenario_definitions(self) -> list[ScenarioConfig]:
        """Get the 10 required scenario definitions."""
        return get_scenario_definitions()

    def generate_report(self) -> str:
        """Generate formatted report of all scenario results."""
        return generate_scenario_report(self.results)

    def save_report(self, filepath: str) -> None:
        """Save report to file."""
        save_report(self.results, filepath)


def run_all_scenarios() -> list[ScenarioResult]:
    """Convenience function to run all 10 scenarios."""
    runner = ScenarioRunner(verbose=True)
    results = runner.run_all_scenarios()
    print("\n" + runner.generate_report())
    return results


if __name__ == "__main__":
    run_all_scenarios()
