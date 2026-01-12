"""Token generation strategies for traffic simulation.

Building Block Contract:
    Setup Data: min_tokens, max_tokens, seed
    Input Data: None
    Output Data: Random token values
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from traffic_tree.core.config import SimulationConfig


class TokenGenerator(ABC):
    """Abstract base for token generation strategies."""

    @abstractmethod
    def generate(self) -> int:
        """Generate a token value.

        Returns:
            Number of tokens to add
        """
        pass


class UniformTokenGenerator(TokenGenerator):
    """Generate tokens uniformly between min and max.

    Uses uniform distribution for fair load simulation.
    """

    def __init__(
        self,
        min_tokens: int = 5,
        max_tokens: int = 50,
        seed: Optional[int] = None,
    ) -> None:
        """Initialize uniform generator.

        Args:
            min_tokens: Minimum tokens per generation
            max_tokens: Maximum tokens per generation
            seed: Random seed for reproducibility
        """
        self.min_tokens = min_tokens
        self.max_tokens = max_tokens
        self._rng = random.Random(seed)

    def generate(self) -> int:
        """Generate uniform random tokens."""
        return self._rng.randint(self.min_tokens, self.max_tokens)

    @classmethod
    def from_config(cls, config: SimulationConfig) -> UniformTokenGenerator:
        """Create generator from configuration."""
        return cls(
            min_tokens=config.min_tokens_per_step,
            max_tokens=config.max_tokens_per_step,
            seed=config.random_seed,
        )


class GaussianTokenGenerator(TokenGenerator):
    """Generate tokens with Gaussian distribution.

    Useful for simulating realistic traffic patterns with
    occasional spikes.
    """

    def __init__(
        self,
        mean: float = 25.0,
        std: float = 10.0,
        min_tokens: int = 1,
        max_tokens: int = 100,
        seed: Optional[int] = None,
    ) -> None:
        """Initialize Gaussian generator.

        Args:
            mean: Mean token value
            std: Standard deviation
            min_tokens: Minimum clamp value
            max_tokens: Maximum clamp value
            seed: Random seed
        """
        self.mean = mean
        self.std = std
        self.min_tokens = min_tokens
        self.max_tokens = max_tokens
        self._rng = random.Random(seed)

    def generate(self) -> int:
        """Generate Gaussian random tokens, clamped to range."""
        value = self._rng.gauss(self.mean, self.std)
        return max(self.min_tokens, min(self.max_tokens, int(value)))


class BurstTokenGenerator(TokenGenerator):
    """Generate tokens with occasional bursts.

    Simulates traffic with periodic high-load events.
    """

    def __init__(
        self,
        base_min: int = 5,
        base_max: int = 20,
        burst_min: int = 80,
        burst_max: int = 150,
        burst_probability: float = 0.1,
        seed: Optional[int] = None,
    ) -> None:
        """Initialize burst generator.

        Args:
            base_min: Normal minimum tokens
            base_max: Normal maximum tokens
            burst_min: Burst minimum tokens
            burst_max: Burst maximum tokens
            burst_probability: Chance of burst (0-1)
            seed: Random seed
        """
        self.base_min = base_min
        self.base_max = base_max
        self.burst_min = burst_min
        self.burst_max = burst_max
        self.burst_probability = burst_probability
        self._rng = random.Random(seed)

    def generate(self) -> int:
        """Generate tokens with possible burst."""
        if self._rng.random() < self.burst_probability:
            return self._rng.randint(self.burst_min, self.burst_max)
        return self._rng.randint(self.base_min, self.base_max)

