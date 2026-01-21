"""
Factory functions for creating BST nodes and agents.

Provides utility functions for problem setup.
"""

from traffic_tree.optimization.models import Agent, NodeTask


def create_bst_nodes(levels: int = 6) -> list[NodeTask]:
    """
    Create nodes for a complete BST with given levels.

    For 6 levels: 2^6 - 1 = 63 nodes

    Args:
        levels: Number of tree levels

    Returns:
        List of NodeTask objects representing BST nodes

    Complexity: O(2^L) where L = levels
    """
    nodes = []
    node_id = 1

    for level in range(1, levels + 1):
        nodes_at_level = 2 ** (level - 1)
        weight = (levels - level + 1) / levels

        for _ in range(nodes_at_level):
            if level <= 2:
                spec = "coordinator"
            elif level <= 4:
                spec = "processor"
            else:
                spec = "worker"

            nodes.append(NodeTask(
                id=node_id,
                level=level,
                weight=weight,
                required_specialization=spec,
            ))
            node_id += 1

    return nodes


def create_default_agents(num_agents: int = 16) -> list[Agent]:
    """
    Create default agent pool for BST allocation.

    Creates a mix of agent types:
    - Coordinators: High capacity, higher cost
    - Processors: Medium capacity and cost
    - Workers: Lower capacity, lower cost

    Args:
        num_agents: Total number of agents to create

    Returns:
        List of Agent objects

    Complexity: O(n) where n = num_agents
    """
    agents = []

    # Distribution: 2 coordinators, 4 processors, 10 workers
    specs = (
        [("coordinator", 8, 15.0, 5.0)] * 2 +
        [("processor", 6, 10.0, 3.0)] * 4 +
        [("worker", 4, 5.0, 1.5)] * (num_agents - 6)
    )

    for i, (spec, capacity, energy, time_cost) in enumerate(specs[:num_agents], 1):
        agents.append(Agent(
            id=i,
            name=f"Agent_{spec}_{i}",
            capacity=capacity,
            energy_cost=energy,
            time_cost=time_cost,
            specialization=spec,
        ))

    return agents
