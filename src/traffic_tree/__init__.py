"""
Traffic Tree - Self-Balancing Binary Tree Traffic Control Simulation

A production-grade simulation system for modeling token-based load distribution
using dynamically expanding binary trees.

Implements HW10 requirements:
- 63-node BST (6 levels)
- LP optimization for agent allocation
- 10 scenario simulations
- Parallel processing support
- Comprehensive complexity analysis

Example:
    >>> from traffic_tree import TrafficControlTree, Config
    >>> config = Config.from_yaml("configs/default.yaml")
    >>> tree = TrafficControlTree(config)
    >>> tree.simulate_traffic()
    >>> tree.balance()
    >>> stats = tree.get_stats()

LP Optimization Example:
    >>> from traffic_tree.optimization import solve_allocation, create_bst_nodes
    >>> nodes = create_bst_nodes(levels=6)  # 63 nodes
    >>> result = solve_allocation(agents, nodes)

Parallel Processing Example:
    >>> from traffic_tree.parallel import ParallelScenarioRunner
    >>> runner = ParallelScenarioRunner(max_workers=4)
    >>> results = runner.run_all_default_scenarios()
"""

__version__ = "2.1.0"
__author__ = "Traffic Tree Research Team"

from traffic_tree.core.config import Config, TreeConfig, SimulationConfig
from traffic_tree.tree.node import Node
from traffic_tree.tree.binary_tree import BinaryTree
from traffic_tree.simulation.traffic_controller import TrafficControlTree
from traffic_tree.balancing.strategies import ThresholdBalancer

# Conditional imports for optimization (requires pulp)
try:
    from traffic_tree.optimization import (
        AgentAllocationOptimizer,
        solve_allocation,
        create_bst_nodes,
        create_default_agents,
        SensitivityAnalyzer,
    )
    OPTIMIZATION_AVAILABLE = True
except ImportError:
    OPTIMIZATION_AVAILABLE = False

# Scenario simulations
from traffic_tree.simulation.scenarios import (
    ScenarioRunner,
    ScenarioConfig,
    run_all_scenarios,
)

# Tree map visualization
from traffic_tree.visualization.tree_map import (
    TreeMapGenerator,
    generate_tree_map,
)

# Parallel processing
from traffic_tree.parallel import (
    ParallelExecutor,
    ParallelMode,
    ParallelScenarioRunner,
    ParallelOptimizer,
)

__all__ = [
    "__version__",
    "Config",
    "TreeConfig",
    "SimulationConfig",
    "Node",
    "BinaryTree",
    "TrafficControlTree",
    "ThresholdBalancer",
    # Scenarios
    "ScenarioRunner",
    "ScenarioConfig",
    "run_all_scenarios",
    # Visualization
    "TreeMapGenerator",
    "generate_tree_map",
    # Parallel processing
    "ParallelExecutor",
    "ParallelMode",
    "ParallelScenarioRunner",
    "ParallelOptimizer",
    # Optimization (conditional)
    "OPTIMIZATION_AVAILABLE",
]

# Add optimization exports if available
if OPTIMIZATION_AVAILABLE:
    __all__.extend([
        "AgentAllocationOptimizer",
        "solve_allocation",
        "create_bst_nodes",
        "create_default_agents",
        "SensitivityAnalyzer",
    ])

