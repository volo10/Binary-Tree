"""
Linear Programming Optimizer for BST Agent Allocation.

Based on Appendix A of the HW10 assignment.
Implements agent allocation optimization using PuLP library.

Mathematical Model:
    Minimize: Sum_ij (c_ij * x_ij)
    Subject to:
        - Each node gets exactly one agent
        - Agent capacity constraints
        - Energy and time budgets
"""

from __future__ import annotations

import time
from typing import Optional

try:
    import pulp
    PULP_AVAILABLE = True
except ImportError:
    PULP_AVAILABLE = False

from traffic_tree.optimization.models import Agent, NodeTask, OptimizationResult


class AgentAllocationOptimizer:
    """
    Optimizes agent allocation to BST nodes using Linear Programming.

    Complexity:
        - Problem Setup: O(n * m) where n = agents, m = nodes
        - Solving: Depends on LP solver (CBC is typically polynomial)
    """

    def __init__(
        self,
        agents: list[Agent],
        nodes: list[NodeTask],
        energy_budget: float = 700.0,
        time_budget: float = 80.0,
    ):
        """Initialize the optimizer with agents, nodes, and budgets."""
        if not PULP_AVAILABLE:
            raise ImportError("PuLP library required. Install with: pip install pulp")

        self.agents = {a.id: a for a in agents}
        self.nodes = {n.id: n for n in nodes}
        self.energy_budget = energy_budget
        self.time_budget = time_budget
        self._problem: Optional[pulp.LpProblem] = None
        self._variables: dict[tuple[int, int], pulp.LpVariable] = {}

    def _calculate_cost(self, agent: Agent, node: NodeTask) -> float:
        """Calculate assignment cost for agent-node pair."""
        level_factor = 1.0 / (node.level ** 0.5)
        spec_factor = 0.8 if agent.specialization == node.required_specialization else 1.0
        base_cost = agent.energy_cost + agent.time_cost
        return node.weight * base_cost * level_factor * spec_factor

    def _calculate_energy(self, agent: Agent, node: NodeTask) -> float:
        """Calculate energy consumption for assignment."""
        return agent.energy_cost * node.weight

    def _calculate_time(self, agent: Agent, node: NodeTask) -> float:
        """Calculate time consumption for assignment."""
        return agent.time_cost * node.weight

    def build_problem(self) -> pulp.LpProblem:
        """Build the LP optimization problem. O(n * m)"""
        self._problem = pulp.LpProblem("BST_Agent_Allocation", pulp.LpMinimize)

        # Create decision variables
        self._variables = {}
        for agent_id in self.agents:
            for node_id in self.nodes:
                var_name = f"x_{agent_id}_{node_id}"
                self._variables[(agent_id, node_id)] = pulp.LpVariable(var_name, cat=pulp.LpBinary)

        # Objective: Minimize total cost
        objective_terms = []
        for (agent_id, node_id), var in self._variables.items():
            cost = self._calculate_cost(self.agents[agent_id], self.nodes[node_id])
            objective_terms.append(cost * var)
        self._problem += pulp.lpSum(objective_terms), "Total_Cost"

        # Constraint 1: Each node gets exactly one agent
        for node_id in self.nodes:
            node_vars = [self._variables[(a_id, node_id)] for a_id in self.agents]
            self._problem += pulp.lpSum(node_vars) == 1, f"Node_{node_id}_Assignment"

        # Constraint 2: Agent capacity limits
        for agent_id, agent in self.agents.items():
            agent_vars = [self._variables[(agent_id, n_id)] for n_id in self.nodes]
            self._problem += pulp.lpSum(agent_vars) <= agent.capacity, f"Agent_{agent_id}_Capacity"

        # Constraint 3: Energy budget
        energy_terms = []
        for (agent_id, node_id), var in self._variables.items():
            energy = self._calculate_energy(self.agents[agent_id], self.nodes[node_id])
            energy_terms.append(energy * var)
        self._problem += pulp.lpSum(energy_terms) <= self.energy_budget, "Energy_Budget"

        # Constraint 4: Time budget
        time_terms = []
        for (agent_id, node_id), var in self._variables.items():
            time_cost = self._calculate_time(self.agents[agent_id], self.nodes[node_id])
            time_terms.append(time_cost * var)
        self._problem += pulp.lpSum(time_terms) <= self.time_budget, "Time_Budget"

        return self._problem

    def solve(self, solver: Optional[str] = None, time_limit: int = 300) -> OptimizationResult:
        """Solve the optimization problem."""
        if self._problem is None:
            self.build_problem()

        lp_solver = pulp.PULP_CBC_CMD(msg=0, timeLimit=time_limit) if solver is None else pulp.getSolver(solver, msg=0, timeLimit=time_limit)

        start_time = time.time()
        self._problem.solve(lp_solver)
        solver_time = time.time() - start_time

        status = pulp.LpStatus[self._problem.status]
        is_optimal = self._problem.status == pulp.LpStatusOptimal

        assignments = {}
        for (agent_id, node_id), var in self._variables.items():
            if var.varValue is not None and var.varValue > 0.5:
                assignments[node_id] = agent_id

        energy_used, time_used = 0.0, 0.0
        for node_id, agent_id in assignments.items():
            energy_used += self._calculate_energy(self.agents[agent_id], self.nodes[node_id])
            time_used += self._calculate_time(self.agents[agent_id], self.nodes[node_id])

        objective_value = pulp.value(self._problem.objective) if is_optimal else float('inf')

        return OptimizationResult(
            status=status,
            objective_value=objective_value,
            assignments=assignments,
            energy_used=energy_used,
            time_used=time_used,
            solver_time=solver_time,
            is_optimal=is_optimal,
        )

    def get_problem_stats(self) -> dict:
        """Get statistics about the optimization problem."""
        if self._problem is None:
            self.build_problem()
        return {
            "num_variables": len(self._variables),
            "num_constraints": len(self._problem.constraints),
            "num_agents": len(self.agents),
            "num_nodes": len(self.nodes),
            "energy_budget": self.energy_budget,
            "time_budget": self.time_budget,
        }


def solve_allocation(
    agents: list[Agent],
    nodes: list[NodeTask],
    energy_budget: float = 700.0,
    time_budget: float = 80.0,
) -> OptimizationResult:
    """Convenience function to solve agent allocation."""
    optimizer = AgentAllocationOptimizer(
        agents=agents, nodes=nodes, energy_budget=energy_budget, time_budget=time_budget
    )
    return optimizer.solve()
