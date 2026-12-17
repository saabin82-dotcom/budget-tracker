"""The ``Budget`` class: a spending limit for one category."""

from budget.exceptions import InvalidAmountError


class Budget:
    """A spending limit for a single category (e.g. Food: 300 €).

    The budget does not store how much was spent. The spent amount is passed
    in by ``BudgetManager``, so the data is never stored twice
    (single source of truth = the list of transactions).
    """

    def __init__(self, category: str, limit: float) -> None:
        """Create a budget.

        Args:
            category: The category this budget applies to.
            limit: Maximum amount in euros. Must be greater than 0.

        Raises:
            InvalidAmountError: If ``limit`` is 0 or negative.
        """
        self._category = category
        # Goes through the property setter below, so the limit is validated.
        self.limit = limit

    @property
    def category(self) -> str:
        """The category name (read-only)."""
        return self._category

    @property
    def limit(self) -> float:
        """The spending limit in euros."""
        return self._limit

    @limit.setter
    def limit(self, value: float) -> None:
        """Set the limit, rejecting zero or negative values."""
        if value <= 0:
            raise InvalidAmountError("Budget limit must be greater than 0")
        self._limit = value

    def remaining(self, spent: float) -> float:
        """Return how much is left. Negative means the budget is exceeded."""
        return self._limit - spent

    def is_exceeded(self, spent: float) -> bool:
        """Return True if ``spent`` is more than the limit."""
        return spent > self._limit

    def __repr__(self) -> str:
        """Developer-friendly text, useful when debugging."""
        return f"Budget(category={self._category!r}, limit={self._limit!r})"
