
import json # to import json file
from datetime import date # to load the dates
from budget.budget import Budget # budget class
from budget.exceptions import EmptyCategoryError
from budget.transaction import Expense, Income, Transaction

class BudgetManager:
    def __init__(self) -> None: #Start with no transactions and no budgets
        self._transactions: list[Transaction] = []
        # Dictionary keyed by category -> only one budget per category.
        self._budgets: dict[str, Budget] = {}

    @property
    def transactions(self) -> list[Transaction]:
        return list(self._transactions)
    @property
    def budgets(self) -> list[Budget]:
        return list(self._budgets.values())

    def add_transaction(self, kind: str, amount: float, category: str,
                        description: str = "",
                        day: date | None = None) -> Transaction: # checks if there is anything if yes shows an error if no transaction
        if not category.strip():
            raise EmptyCategoryError("Category can't be empty")
        # Simple factory: decide which subclass to create.
        if kind == "income":
            transaction = Income(amount, category, description, day)
        else:
            transaction = Expense(amount, category, description, day)
        self._transactions.append(transaction)
        return transaction

    def delete_transaction(self, index: int) -> None: # delete any transaction
        self._transactions.pop(index)

    def set_budget(self, category: str, limit: float) -> None: # to set the limit of the budget
        self._budgets[category] = Budget(category, limit)

    def get_balance(self) -> float: #gets u the balance
        def get_balance(self) -> float:
            balance = 0
            for transaction in self._transactions: #checks every transactions
                balance = transaction.apply(balance)
            return balance
        balance = 0
        for transaction in self._transactions:
            balance = transaction.apply(balance) # adds the income and subtract the expense
        return balance

    def get_total_income(self) -> float:
        return sum(t.amount for t in self._transactions if isinstance(t, Income))

    def get_total_expenses(self) -> float:
        return sum(t.amount for t in self._transactions if isinstance(t, Expense))

    def spent_in(self, category: str) -> float:
        return sum(
            t.amount
            for t in self._transactions
            if isinstance(t, Expense) and t.category == category
        )
    def spending_by_category(self) -> dict[str, float]:
        result: dict[str, float] = {}
        for t in self._transactions:
            if isinstance(t, Expense):
                result[t.category] = result.get(t.category, 0) + t.amount
        return result

    def get_warnings(self) -> list[str]:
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
        data = {
            "transactions": [t.to_dict() for t in self._transactions],
            "budgets": {b.category: b.limit for b in self._budgets.values()},
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self, path: str) -> None:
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
