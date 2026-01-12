"""
Traffic Tree - Self-Balancing Binary Tree Traffic Control Simulation

A production-grade simulation system for modeling token-based load distribution
using dynamically expanding binary trees.

Example:
    >>> from traffic_tree import TrafficControlTree, Config
    >>> config = Config.from_yaml("configs/default.yaml")
    >>> tree = TrafficControlTree(config)
    >>> tree.simulate_traffic()
    >>> tree.balance()
    >>> stats = tree.get_stats()
"""

__version__ = "1.0.0"
__author__ = "Traffic Tree Research Team"

from traffic_tree.core.config import Config, TreeConfig, SimulationConfig
from traffic_tree.tree.node import Node
from traffic_tree.tree.binary_tree import BinaryTree
from traffic_tree.simulation.traffic_controller import TrafficControlTree
from traffic_tree.balancing.strategies import ThresholdBalancer

__all__ = [
    "__version__",
    "Config",
    "TreeConfig",
    "SimulationConfig",
    "Node",
    "BinaryTree",
    "TrafficControlTree",
    "ThresholdBalancer",
]

