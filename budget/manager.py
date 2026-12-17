"""``BudgetManager``: the service layer that ties everything together.

The manager *owns* the transactions and budgets (composition) and contains
the business logic: totals, balance, budget warnings and saving/loading.
The Streamlit UI (``app.py``) only talks to this class, never to the data
directly. That keeps the logic testable without a user interface.
"""

import json
from datetime import date

from budget.budget import Budget
from budget.exceptions import EmptyCategoryError
from budget.transaction import Expense, Income, Transaction


class BudgetManager:
    """Stores all transactions and budgets and answers questions about them."""

    def __init__(self) -> None:
        """Start with no transactions and no budgets."""
        self._transactions: list[Transaction] = []
        # Dictionary keyed by category -> only one budget per category.
        self._budgets: dict[str, Budget] = {}

    @property
    def transactions(self) -> list[Transaction]:
        """A *copy* of the transaction list.

        Returning a copy protects the internal list: code outside the class
        cannot append or remove items without going through the manager.
        """
        return list(self._transactions)

    @property
    def budgets(self) -> list[Budget]:
        """A copy of all budgets as a list."""
        return list(self._budgets.values())

    def add_transaction(self, kind: str, amount: float, category: str,
                        description: str = "",
                        day: date | None = None) -> Transaction:
        """Create an ``Income`` or ``Expense`` and store it.

        Args:
            kind: "income" creates an Income; anything else an Expense.
            amount: Amount in euros (> 0, checked by Transaction).
            category: Category name, must not be empty.
            description: Optional note.
            day: Date of the transaction (defaults to today).

        Returns:
            The new transaction object.

        Raises:
            EmptyCategoryError: If the category is empty or only spaces.
            InvalidAmountError: If the amount is 0 or negative.
        """
        if not category.strip():
            raise EmptyCategoryError("Category can't be empty")
        # Simple factory: decide which subclass to create.
        if kind == "income":
            transaction = Income(amount, category, description, day)
        else:
            transaction = Expense(amount, category, description, day)
        self._transactions.append(transaction)
        return transaction

    def delete_transaction(self, index: int) -> None:
        """Remove the transaction at position ``index``."""
        self._transactions.pop(index)

    def set_budget(self, category: str, limit: float) -> None:
        """Create or replace the budget for a category."""
        self._budgets[category] = Budget(category, limit)

    def get_balance(self) -> float:
        """Return income minus expenses.

        Polymorphism: we do not check the type here. Each transaction
        knows itself whether it adds or subtracts (``apply``).
        """
        balance = 0
        for transaction in self._transactions:
            balance = transaction.apply(balance)
        return balance

    def get_total_income(self) -> float:
        """Return the sum of all incomes."""
        return sum(t.amount for t in self._transactions if isinstance(t, Income))

    def get_total_expenses(self) -> float:
        """Return the sum of all expenses."""
        return sum(t.amount for t in self._transactions if isinstance(t, Expense))

    def spent_in(self, category: str) -> float:
        """Return how much was spent (expenses only) in one category."""
        return sum(
            t.amount
            for t in self._transactions
            if isinstance(t, Expense) and t.category == category
        )

    def spending_by_category(self) -> dict[str, float]:
        """Return a dictionary {category: total spent}, used for the chart."""
        result: dict[str, float] = {}
        for t in self._transactions:
            if isinstance(t, Expense):
                result[t.category] = result.get(t.category, 0) + t.amount
        return result

    def get_warnings(self) -> list[str]:
        """Return a message for every budget that has been exceeded."""
        warnings = []
        for budget in self._budgets.values():
            spent = self.spent_in(budget.category)
            if budget.is_exceeded(spent):
                over = -budget.remaining(spent)
                warnings.append(
                    f"You went over your {budget.category} budget by {over:.2f} €"
                )
        return warnings

    def save(self, path: str) -> None:
        """Save all transactions and budgets to a JSON file."""
        data = {
            "transactions": [t.to_dict() for t in self._transactions],
            "budgets": {b.category: b.limit for b in self._budgets.values()},
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self, path: str) -> None:
        """Load transactions and budgets from a JSON file.

        If the file does not exist yet (first start), nothing happens.
        Objects are rebuilt through ``add_transaction`` and ``set_budget``,
        so loaded data is validated exactly like new data.
        """
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return

        for t in data["transactions"]:
            day = date.fromisoformat(t["date"])
            self.add_transaction(t["type"], t["amount"], t["category"],
                                 t["description"], day)
        for category, limit in data["budgets"].items():
            self.set_budget(category, limit)
