"""
Sensitivity Analysis for Agent Allocation Optimization

Analyzes how changes in parameters affect the optimization results.
Based on Appendix A of HW10 assignment.

Key analyses:
1. Energy budget sensitivity
2. Time budget sensitivity
3. Agent capacity sensitivity
4. Cost coefficient sensitivity
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Callable
import copy

from traffic_tree.optimization.models import Agent, NodeTask, OptimizationResult
from traffic_tree.optimization.node_factory import create_bst_nodes, create_default_agents
from traffic_tree.optimization.lp_optimizer import AgentAllocationOptimizer


@dataclass
class SensitivityPoint:
    """Single point in sensitivity analysis."""
    parameter_value: float
    objective_value: float
    is_feasible: bool
    energy_used: float
    time_used: float
    assignments: dict[int, int]


@dataclass
class SensitivityResult:
    """Results of sensitivity analysis for one parameter."""
    parameter_name: str
    base_value: float
    points: list[SensitivityPoint]
    shadow_price: Optional[float] = None  # Rate of change at optimum

    def get_feasible_range(self) -> tuple[float, float]:
        """Get range of parameter values where problem is feasible."""
        feasible = [p for p in self.points if p.is_feasible]
        if not feasible:
            return (float('inf'), float('-inf'))
        values = [p.parameter_value for p in feasible]
        return (min(values), max(values))

    def get_objective_at(self, value: float) -> Optional[float]:
        """Interpolate objective value at given parameter value."""
        for p in self.points:
            if abs(p.parameter_value - value) < 1e-6:
                return p.objective_value if p.is_feasible else None
        return None


class SensitivityAnalyzer:
    """
    Performs sensitivity analysis on the agent allocation problem.

    Analyzes how changes in:
    - Energy budget
    - Time budget
    - Agent capacities
    - Cost coefficients

    affect the optimal solution.

    Complexity: O(k * solve_time) where k = number of parameter variations
    """

    def __init__(
        self,
        agents: list[Agent],
        nodes: list[NodeTask],
        base_energy_budget: float = 700.0,
        base_time_budget: float = 80.0,
    ):
        """
        Initialize sensitivity analyzer.

        Args:
            agents: List of agents (will be copied for modifications)
            nodes: List of nodes (will be copied for modifications)
            base_energy_budget: Baseline energy budget
            base_time_budget: Baseline time budget
        """
        self.base_agents = agents
        self.base_nodes = nodes
        self.base_energy_budget = base_energy_budget
        self.base_time_budget = base_time_budget

    def analyze_energy_budget(
        self,
        min_budget: float = 300.0,
        max_budget: float = 1200.0,
        steps: int = 10,
    ) -> SensitivityResult:
        """
        Analyze sensitivity to energy budget changes.

        Complexity: O(steps * solve_time)
        """
        points = []
        step_size = (max_budget - min_budget) / (steps - 1)

        for i in range(steps):
            budget = min_budget + i * step_size
            optimizer = AgentAllocationOptimizer(
                agents=copy.deepcopy(self.base_agents),
                nodes=copy.deepcopy(self.base_nodes),
                energy_budget=budget,
                time_budget=self.base_time_budget,
            )
            result = optimizer.solve()

            points.append(SensitivityPoint(
                parameter_value=budget,
                objective_value=result.objective_value if result.is_optimal else float('inf'),
                is_feasible=result.is_optimal,
                energy_used=result.energy_used,
                time_used=result.time_used,
                assignments=result.assignments,
            ))

        # Calculate shadow price (approximate derivative at base value)
        shadow_price = self._calculate_shadow_price(
            points, self.base_energy_budget
        )

        return SensitivityResult(
            parameter_name="energy_budget",
            base_value=self.base_energy_budget,
            points=points,
            shadow_price=shadow_price,
        )

    def analyze_time_budget(
        self,
        min_budget: float = 40.0,
        max_budget: float = 150.0,
        steps: int = 10,
    ) -> SensitivityResult:
        """
        Analyze sensitivity to time budget changes.

        Complexity: O(steps * solve_time)
        """
        points = []
        step_size = (max_budget - min_budget) / (steps - 1)

        for i in range(steps):
            budget = min_budget + i * step_size
            optimizer = AgentAllocationOptimizer(
                agents=copy.deepcopy(self.base_agents),
                nodes=copy.deepcopy(self.base_nodes),
                energy_budget=self.base_energy_budget,
                time_budget=budget,
            )
            result = optimizer.solve()

            points.append(SensitivityPoint(
                parameter_value=budget,
                objective_value=result.objective_value if result.is_optimal else float('inf'),
                is_feasible=result.is_optimal,
                energy_used=result.energy_used,
                time_used=result.time_used,
                assignments=result.assignments,
            ))

        shadow_price = self._calculate_shadow_price(
            points, self.base_time_budget
        )

        return SensitivityResult(
            parameter_name="time_budget",
            base_value=self.base_time_budget,
            points=points,
            shadow_price=shadow_price,
        )

    def analyze_agent_capacity(
        self,
        agent_id: int,
        min_capacity: int = 1,
        max_capacity: int = 15,
        steps: int = 8,
    ) -> SensitivityResult:
        """
        Analyze sensitivity to specific agent's capacity.

        Complexity: O(steps * solve_time)
        """
        points = []
        base_capacity = None

        for agent in self.base_agents:
            if agent.id == agent_id:
                base_capacity = agent.capacity
                break

        if base_capacity is None:
            raise ValueError(f"Agent {agent_id} not found")

        step_size = (max_capacity - min_capacity) / (steps - 1)

        for i in range(steps):
            capacity = int(min_capacity + i * step_size)

            # Modify agent capacity
            modified_agents = copy.deepcopy(self.base_agents)
            for agent in modified_agents:
                if agent.id == agent_id:
                    agent.capacity = capacity
                    break

            optimizer = AgentAllocationOptimizer(
                agents=modified_agents,
                nodes=copy.deepcopy(self.base_nodes),
                energy_budget=self.base_energy_budget,
                time_budget=self.base_time_budget,
            )
            result = optimizer.solve()

            points.append(SensitivityPoint(
                parameter_value=float(capacity),
                objective_value=result.objective_value if result.is_optimal else float('inf'),
                is_feasible=result.is_optimal,
                energy_used=result.energy_used,
                time_used=result.time_used,
                assignments=result.assignments,
            ))

        shadow_price = self._calculate_shadow_price(points, float(base_capacity))

        return SensitivityResult(
            parameter_name=f"agent_{agent_id}_capacity",
            base_value=float(base_capacity),
            points=points,
            shadow_price=shadow_price,
        )

    def run_full_analysis(self) -> dict[str, SensitivityResult]:
        """
        Run complete sensitivity analysis on all parameters.

        Returns:
            Dictionary mapping parameter names to results

        Complexity: O(4 * steps * solve_time)
        """
        results = {}

        # Energy budget
        results["energy_budget"] = self.analyze_energy_budget()

        # Time budget
        results["time_budget"] = self.analyze_time_budget()

        # First two agents' capacities
        if len(self.base_agents) >= 1:
            results["agent_1_capacity"] = self.analyze_agent_capacity(
                self.base_agents[0].id
            )
        if len(self.base_agents) >= 2:
            results["agent_2_capacity"] = self.analyze_agent_capacity(
                self.base_agents[1].id
            )

        return results

    def _calculate_shadow_price(
        self,
        points: list[SensitivityPoint],
        base_value: float,
    ) -> Optional[float]:
        """
        Calculate shadow price (rate of change) at base value.

        Uses finite difference approximation.
        """
        feasible_points = [p for p in points if p.is_feasible]
        if len(feasible_points) < 2:
            return None

        # Find points closest to base value
        sorted_points = sorted(feasible_points, key=lambda p: abs(p.parameter_value - base_value))

        if len(sorted_points) < 2:
            return None

        p1, p2 = sorted_points[0], sorted_points[1]

        if abs(p2.parameter_value - p1.parameter_value) < 1e-6:
            return None

        # Finite difference
        shadow_price = (p2.objective_value - p1.objective_value) / (
            p2.parameter_value - p1.parameter_value
        )

        return shadow_price

    def generate_report(self, results: dict[str, SensitivityResult]) -> str:
        """
        Generate a formatted sensitivity analysis report.

        Args:
            results: Results from run_full_analysis()

        Returns:
            Formatted string report
        """
        lines = [
            "=" * 60,
            "SENSITIVITY ANALYSIS REPORT",
            "=" * 60,
            "",
        ]

        for param_name, result in results.items():
            lines.append(f"Parameter: {param_name}")
            lines.append(f"Base Value: {result.base_value:.2f}")

            feasible_range = result.get_feasible_range()
            lines.append(
                f"Feasible Range: [{feasible_range[0]:.2f}, {feasible_range[1]:.2f}]"
            )

            if result.shadow_price is not None:
                lines.append(f"Shadow Price: {result.shadow_price:.4f}")

            lines.append("")
            lines.append("Value | Objective | Feasible | Energy | Time")
            lines.append("-" * 50)

            for point in result.points:
                feasible_str = "Yes" if point.is_feasible else "No"
                obj_str = f"{point.objective_value:.2f}" if point.is_feasible else "Inf"
                lines.append(
                    f"{point.parameter_value:6.1f} | {obj_str:9s} | {feasible_str:8s} | "
                    f"{point.energy_used:6.1f} | {point.time_used:5.1f}"
                )

            lines.append("")
            lines.append("-" * 60)
            lines.append("")

        return "\n".join(lines)


def run_sensitivity_demo():
    """
    Demonstrate sensitivity analysis on 63-node BST.

    This implements the sensitivity analysis from Appendix A.
    """
    print("Creating 63-node BST (6 levels)...")
    nodes = create_bst_nodes(levels=6)
    print(f"Created {len(nodes)} nodes")

    print("\nCreating 16 agents...")
    agents = create_default_agents(num_agents=16)
    print(f"Created {len(agents)} agents")

    print("\nRunning sensitivity analysis...")
    analyzer = SensitivityAnalyzer(
        agents=agents,
        nodes=nodes,
        base_energy_budget=700.0,
        base_time_budget=80.0,
    )

    results = analyzer.run_full_analysis()

    print("\n" + analyzer.generate_report(results))

    return results


if __name__ == "__main__":
    run_sensitivity_demo()
