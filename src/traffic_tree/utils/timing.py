"""Timing utilities for performance measurement."""

from __future__ import annotations

import time
from contextlib import contextmanager
from functools import wraps
from typing import Callable, Generator, TypeVar

T = TypeVar("T")


class Timer:
    """Context manager for timing code blocks.

    Example:
        >>> with Timer() as t:
        ...     # code to time
        >>> print(f"Elapsed: {t.elapsed:.3f}s")
    """

    def __init__(self) -> None:
        self.start_time: float = 0
        self.end_time: float = 0
        self.elapsed: float = 0

    def __enter__(self) -> Timer:
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, *args: object) -> None:
        self.end_time = time.perf_counter()
        self.elapsed = self.end_time - self.start_time


@contextmanager
def timed(name: str = "Operation") -> Generator[Timer, None, None]:
    """Context manager that prints elapsed time.

    Args:
        name: Name to display in output

    Yields:
        Timer object with elapsed time
    """
    timer = Timer()
    try:
        timer.start_time = time.perf_counter()
        yield timer
    finally:
        timer.end_time = time.perf_counter()
        timer.elapsed = timer.end_time - timer.start_time
        print(f"{name}: {timer.elapsed:.4f}s")


def time_function(func: Callable[..., T]) -> Callable[..., T]:
    """Decorator to time function execution.

    Args:
        func: Function to time

    Returns:
        Wrapped function that prints execution time
    """

    @wraps(func)
    def wrapper(*args: object, **kwargs: object) -> T:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__}: {elapsed:.4f}s")
        return result

    return wrapper

