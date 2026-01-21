"""
Input Validation Module for Traffic Tree.

Provides comprehensive validation for all inputs following submission guidelines.
Implements the validation requirements from the Building Blocks design pattern.
"""

from __future__ import annotations

from typing import Any, Optional
from traffic_tree.core.exceptions import ConfigurationError


class ValidationError(ConfigurationError):
    """Raised when input validation fails."""
    pass


def validate_positive_int(value: Any, name: str, min_val: int = 1) -> int:
    """
    Validate that value is a positive integer.

    Args:
        value: Value to validate
        name: Parameter name for error messages
        min_val: Minimum allowed value (default: 1)

    Returns:
        Validated integer

    Raises:
        ValidationError: If validation fails
    """
    if not isinstance(value, int):
        raise ValidationError(f"{name} must be an integer, got {type(value).__name__}")
    if value < min_val:
        raise ValidationError(f"{name} must be >= {min_val}, got {value}")
    return value


def validate_positive_float(value: Any, name: str, min_val: float = 0.0) -> float:
    """
    Validate that value is a positive float.

    Args:
        value: Value to validate
        name: Parameter name for error messages
        min_val: Minimum allowed value (default: 0.0)

    Returns:
        Validated float

    Raises:
        ValidationError: If validation fails
    """
    if not isinstance(value, (int, float)):
        raise ValidationError(f"{name} must be a number, got {type(value).__name__}")
    if value < min_val:
        raise ValidationError(f"{name} must be >= {min_val}, got {value}")
    return float(value)


def validate_range(value: Any, name: str, min_val: float, max_val: float) -> float:
    """
    Validate that value is within a range.

    Args:
        value: Value to validate
        name: Parameter name for error messages
        min_val: Minimum allowed value
        max_val: Maximum allowed value

    Returns:
        Validated value

    Raises:
        ValidationError: If validation fails
    """
    if not isinstance(value, (int, float)):
        raise ValidationError(f"{name} must be a number, got {type(value).__name__}")
    if value < min_val or value > max_val:
        raise ValidationError(f"{name} must be in [{min_val}, {max_val}], got {value}")
    return float(value)


def validate_non_empty_list(value: Any, name: str) -> list:
    """
    Validate that value is a non-empty list.

    Args:
        value: Value to validate
        name: Parameter name for error messages

    Returns:
        Validated list

    Raises:
        ValidationError: If validation fails
    """
    if not isinstance(value, list):
        raise ValidationError(f"{name} must be a list, got {type(value).__name__}")
    if len(value) == 0:
        raise ValidationError(f"{name} cannot be empty")
    return value


def validate_tree_levels(levels: int) -> int:
    """Validate tree levels parameter."""
    validate_positive_int(levels, "levels")
    if levels > 20:
        raise ValidationError(f"levels cannot exceed 20, got {levels}")
    return levels


def validate_token_threshold(threshold: int) -> int:
    """Validate token threshold parameter."""
    return validate_positive_int(threshold, "token_threshold")


def validate_budget(budget: float, name: str) -> float:
    """Validate budget parameter (energy or time)."""
    return validate_positive_float(budget, name, min_val=0.1)


def validate_agent_count(count: int) -> int:
    """Validate agent count parameter."""
    validate_positive_int(count, "agent_count")
    if count > 1000:
        raise ValidationError(f"agent_count cannot exceed 1000, got {count}")
    return count


def validate_simulation_steps(steps: int) -> int:
    """Validate simulation steps parameter."""
    validate_positive_int(steps, "simulation_steps")
    if steps > 10000:
        raise ValidationError(f"simulation_steps cannot exceed 10000, got {steps}")
    return steps


def validate_worker_count(workers: Optional[int]) -> Optional[int]:
    """Validate parallel worker count."""
    if workers is None:
        return None
    validate_positive_int(workers, "max_workers")
    if workers > 64:
        raise ValidationError(f"max_workers cannot exceed 64, got {workers}")
    return workers


class InputValidator:
    """
    Centralized input validation for Traffic Tree.

    Building Block Design:
        Input:  Raw user inputs
        Output: Validated inputs or ValidationError
        Setup:  None (stateless)
    """

    @staticmethod
    def validate_tree_config(levels: int, threshold: int, max_depth: int = 20) -> dict:
        """Validate tree configuration parameters."""
        return {
            "levels": validate_tree_levels(levels),
            "threshold": validate_token_threshold(threshold),
            "max_depth": validate_positive_int(max_depth, "max_depth"),
        }

    @staticmethod
    def validate_simulation_config(
        min_tokens: int,
        max_tokens: int,
        steps: int,
    ) -> dict:
        """Validate simulation configuration parameters."""
        min_t = validate_positive_int(min_tokens, "min_tokens_per_step", min_val=0)
        max_t = validate_positive_int(max_tokens, "max_tokens_per_step")

        if min_t > max_t:
            raise ValidationError(
                f"min_tokens ({min_t}) cannot exceed max_tokens ({max_t})"
            )

        return {
            "min_tokens": min_t,
            "max_tokens": max_t,
            "steps": validate_simulation_steps(steps),
        }

    @staticmethod
    def validate_optimization_config(
        energy_budget: float,
        time_budget: float,
        agent_count: int,
    ) -> dict:
        """Validate optimization configuration parameters."""
        return {
            "energy_budget": validate_budget(energy_budget, "energy_budget"),
            "time_budget": validate_budget(time_budget, "time_budget"),
            "agent_count": validate_agent_count(agent_count),
        }
