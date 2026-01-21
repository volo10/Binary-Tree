"""
Scenario data models for BST Agent Management simulations.

Contains dataclasses for scenario configuration and results.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Callable


@dataclass
class ScenarioResult:
    """Results from running a scenario."""
    scenario_name: str
    scenario_id: int
    description: str

    # Initial state
    initial_nodes: int
    initial_leaves: int
    initial_depth: int

    # Final state
    final_nodes: int
    final_leaves: int
    final_depth: int
    total_tokens: int

    # Performance metrics
    steps_run: int
    expansions: int
    max_tokens_on_leaf: int
    min_tokens_on_leaf: int
    avg_tokens_per_leaf: float

    # Timing
    execution_time_ms: float

    # Configuration used
    config_summary: dict


@dataclass
class ScenarioConfig:
    """Configuration for a scenario."""
    name: str
    description: str
    initial_levels: int = 6  # 63 nodes by default
    token_threshold: int = 100
    min_tokens_per_step: int = 5
    max_tokens_per_step: int = 50
    simulation_steps: int = 20
    random_seed: Optional[int] = None
    custom_setup: Optional[Callable] = None
