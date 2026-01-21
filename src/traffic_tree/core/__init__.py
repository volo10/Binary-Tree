"""Core components: configuration, base classes, and exceptions."""

from traffic_tree.core.config import Config, TreeConfig, SimulationConfig
from traffic_tree.core.exceptions import (
    TrafficTreeError,
    ConfigurationError,
    TreeOperationError,
    SimulationError,
)
from traffic_tree.core.validation import (
    ValidationError,
    InputValidator,
    validate_positive_int,
    validate_positive_float,
    validate_tree_levels,
    validate_budget,
)

__all__ = [
    "Config",
    "TreeConfig",
    "SimulationConfig",
    "TrafficTreeError",
    "ConfigurationError",
    "TreeOperationError",
    "SimulationError",
    "ValidationError",
    "InputValidator",
    "validate_positive_int",
    "validate_positive_float",
    "validate_tree_levels",
    "validate_budget",
]

