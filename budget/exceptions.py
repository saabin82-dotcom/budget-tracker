"""Custom exceptions for the budget tracker.

All errors inherit from ``BudgetError``. That way the user interface can catch
*one* exception type (``except BudgetError``) and show a friendly message
instead of crashing.
"""


class BudgetError(Exception):
    """Base class for every error raised by the budget package."""


class InvalidAmountError(BudgetError):
    """Raised when an amount or a budget limit is zero or negative."""


class EmptyCategoryError(BudgetError):
    """Raised when a transaction is created without a category."""
