"""Custom exceptions for Traffic Tree framework.

Defines exception hierarchy for clear error handling and debugging.
"""

from __future__ import annotations

from typing import Optional


class TrafficTreeError(Exception):
    """Base exception for all Traffic Tree errors."""

    def __init__(self, message: str, details: Optional[dict] = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __str__(self) -> str:
        if self.details:
            detail_str = ", ".join(f"{k}={v}" for k, v in self.details.items())
            return f"{self.message} ({detail_str})"
        return self.message


class ConfigurationError(TrafficTreeError):
    """Raised when configuration is invalid or missing."""

    pass


class TreeOperationError(TrafficTreeError):
    """Raised when tree operation fails."""

    pass


class SimulationError(TrafficTreeError):
    """Raised when simulation encounters an error."""

    pass


class BalancingError(TrafficTreeError):
    """Raised when tree balancing fails."""

    pass

