"""
Data models for LP optimization.

Contains Agent, NodeTask, and OptimizationResult dataclasses.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Agent:
    """Represents an AI agent with capabilities and costs."""
    id: int
    name: str
    capacity: int  # Max nodes this agent can handle
    energy_cost: float  # Energy cost per node
    time_cost: float  # Time cost per node
    specialization: str = "general"  # Agent specialization type


@dataclass
class NodeTask:
    """Represents a task/node in the BST that needs an agent."""
    id: int
    level: int
    weight: float  # Task complexity weight
    required_specialization: str = "general"


@dataclass
class OptimizationResult:
    """Result of the LP optimization."""
    status: str
    objective_value: float
    assignments: dict[int, int]  # node_id -> agent_id
    energy_used: float
    time_used: float
    solver_time: float
    is_optimal: bool
    gap: float = 0.0

    def get_agent_for_node(self, node_id: int) -> Optional[int]:
        """Get assigned agent for a node."""
        return self.assignments.get(node_id)

    def get_nodes_for_agent(self, agent_id: int) -> list[int]:
        """Get all nodes assigned to an agent."""
        return [n for n, a in self.assignments.items() if a == agent_id]
