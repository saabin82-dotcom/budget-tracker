"""Transaction classes: the abstract ``Transaction`` and its two subclasses.

Design idea (inheritance + polymorphism):
    ``Income`` and ``Expense`` share the same data (amount, category,
    description, date), so that data lives once in the base class.
    They differ only in *how they change the balance*, so each subclass
    implements its own ``apply()`` method.
"""

from abc import ABC, abstractmethod
from datetime import date

from budget.exceptions import InvalidAmountError


class Transaction(ABC):
    """Abstract base class for a single money movement.

    It cannot be created directly (it is an ABC); you create an
    ``Income`` or an ``Expense`` instead.

    Attributes are private (``_amount`` ...) and exposed through read-only
    properties, so a transaction cannot be changed after it is created.
    """

    def __init__(self, amount: float, category: str,
                 description: str = "", day: date | None = None) -> None:
        """Create a transaction.

        Args:
            amount: Money amount in euros. Must be greater than 0.
            category: Category name, e.g. "Food".
            description: Optional free-text note.
            day: Date of the transaction. Defaults to today.

        Raises:
            InvalidAmountError: If ``amount`` is 0 or negative.
        """
        # Validating in the constructor guarantees the invariant
        # "amount > 0" for every transaction object that exists.
        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than 0")
        self._amount = amount
        self._category = category
        self._description = description
        self._date = day or date.today()

    # --- Read-only properties (encapsulation: no setters on purpose) ---

    @property
    def amount(self) -> float:
        """The amount in euros (always positive)."""
        return self._amount

    @property
    def category(self) -> str:
        """The category name."""
        return self._category

    @property
    def description(self) -> str:
        """The optional description."""
        return self._description

    @property
    def date(self) -> date:
        """The date of the transaction."""
        return self._date

    @abstractmethod
    def apply(self, balance: float) -> float:
        """Return the new balance after this transaction is applied.

        Every subclass must implement this (polymorphism).
        """

    def to_dict(self) -> dict:
        """Convert the transaction to a dictionary so it can be saved as JSON.

        The "type" key ("income" or "expense") comes from the class name,
        so ``BudgetManager.load()`` knows which class to rebuild.
        """
        return {
            "type": self.__class__.__name__.lower(),
            "amount": self._amount,
            "category": self._category,
            "description": self._description,
            "date": self._date.isoformat(),
        }

    def __str__(self) -> str:
        """Readable text, used in the delete drop-down of the app."""
        return f"{self._date} | {self._category} | {self._amount:.2f} €"

    def __repr__(self) -> str:
        """Developer-friendly text, useful when debugging."""
        return (f"{self.__class__.__name__}(amount={self._amount!r}, "
                f"category={self._category!r}, date={self._date!r})")


class Income(Transaction):
    """Money coming in (e.g. salary). Increases the balance."""

    def apply(self, balance: float) -> float:
        """Add the amount to the balance."""
        return balance + self._amount


class Expense(Transaction):
    """Money going out (e.g. food, rent). Decreases the balance."""

    def apply(self, balance: float) -> float:
        """Subtract the amount from the balance."""
        return balance - self._amount
