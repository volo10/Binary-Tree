"""Configuration management for Traffic Tree.

Implements hierarchical configuration with YAML loading and environment overrides.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional, Union

import yaml
from dotenv import load_dotenv

from traffic_tree.core.exceptions import ConfigurationError


@dataclass
class TreeConfig:
    """Binary tree structure configuration."""

    initial_levels: int = 4
    token_threshold: int = 100
    max_depth: int = 20
    min_tokens_per_leaf: int = 0
    max_tokens_per_leaf: int = 500

    def validate(self) -> None:
        """Validate tree configuration."""
        if self.initial_levels < 1:
            raise ConfigurationError("initial_levels must be at least 1")
        if self.token_threshold <= 0:
            raise ConfigurationError("token_threshold must be positive")
        if self.max_depth < self.initial_levels:
            raise ConfigurationError("max_depth must be >= initial_levels")


@dataclass
class SimulationConfig:
    """Traffic simulation configuration."""

    min_tokens_per_step: int = 5
    max_tokens_per_step: int = 50
    auto_balance: bool = True
    balance_check_interval: int = 1
    random_seed: Optional[int] = None

    def validate(self) -> None:
        """Validate simulation configuration."""
        if self.min_tokens_per_step < 0:
            raise ConfigurationError("min_tokens_per_step must be non-negative")
        if self.max_tokens_per_step < self.min_tokens_per_step:
            raise ConfigurationError("max_tokens must be >= min_tokens")


@dataclass
class VisualizationConfig:
    """Visualization and output configuration."""

    show_tree: bool = True
    show_stats: bool = True
    show_balance_bar: bool = True
    bar_width: int = 40
    use_colors: bool = True
    delay_seconds: float = 0.5


@dataclass
class Config:
    """Master configuration container."""

    tree: TreeConfig = field(default_factory=TreeConfig)
    simulation: SimulationConfig = field(default_factory=SimulationConfig)
    visualization: VisualizationConfig = field(default_factory=VisualizationConfig)
    output_dir: Path = field(default_factory=lambda: Path("outputs"))
    verbose: bool = True

    @classmethod
    def from_yaml(cls, path: Union[str, Path]) -> Config:
        """Load configuration from YAML file."""
        load_dotenv()
        path = Path(path)

        if not path.exists():
            raise ConfigurationError(f"Config file not found: {path}")

        with open(path) as f:
            data = yaml.safe_load(f) or {}

        return cls._from_dict(data)

    @classmethod
    def _from_dict(cls, data: dict[str, Any]) -> Config:
        """Create Config from dictionary."""
        tree = TreeConfig(**data.get("tree", {}))
        simulation = SimulationConfig(**data.get("simulation", {}))
        visualization = VisualizationConfig(**data.get("visualization", {}))

        return cls(
            tree=tree,
            simulation=simulation,
            visualization=visualization,
            output_dir=Path(os.getenv("OUTPUT_DIR", data.get("output_dir", "outputs"))),
            verbose=data.get("verbose", True),
        )

    @classmethod
    def default(cls) -> Config:
        """Create default configuration."""
        return cls()

    def validate(self) -> None:
        """Validate all configuration sections."""
        self.tree.validate()
        self.simulation.validate()

    def to_dict(self) -> dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            "tree": self.tree.__dict__,
            "simulation": self.simulation.__dict__,
            "visualization": self.visualization.__dict__,
            "output_dir": str(self.output_dir),
            "verbose": self.verbose,
        }

