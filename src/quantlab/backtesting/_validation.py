"""Input contracts for the accounting layer"""

from math import isfinite
from numbers import Real


def finite(value: float, name: str) -> float:
    """Return a finite real number, excluding booleans"""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite real number.")
    try:
        result = float(value)
    except (ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite real number.") from exc
    if not isfinite(result):
        raise ValueError(f"{name} must be a finite real number.")
    return result


def positive(value: float, name: str) -> float:
    """Require a strictly positive real number."""
    result = finite(value, name)
    if result <= 0:
        raise ValueError(f"{name} must be positive.")
    return result


def nonnegative(value: float, name: str) -> float:
    """Require a nonnegative real number."""
    result = finite(value, name)
    if result < 0:
        raise ValueError(f"{name} must be nonnegative.")
    return result


def normalize_symbol(symbol: str) -> str:
    """Normalize a single instrument identifier."""
    if not isinstance(symbol, str):
        raise ValueError("symbol must be a string.")
    result = symbol.strip().upper()
    if not result or any(char.isspace() for char in result) or "," in result:
        raise ValueError("symbol must be a nonempty single instrument identifier.")
    return result
