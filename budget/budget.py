
from budget.exceptions import InvalidAmountError

class Budget:
    def __init__(self, category: str, limit: float) -> None:
        self._category = category
        # Goes through the property setter below, so the limit is validated.
        self.limit = limit

    @property
    def category(self) -> str:
        return self._category

    @property
    def limit(self) -> float:
        return self._limit

    @limit.setter
    def limit(self, value: float) -> None:
        if value <= 0:
            raise InvalidAmountError("Budget limit must be greater than 0")
        self._limit = value

    def remaining(self, spent: float) -> float:
        return self._limit - spent

    def is_exceeded(self, spent: float) -> bool:
        return spent > self._limit

    def __repr__(self) -> str:
        return f"Budget(category={self._category!r}, limit={self._limit!r})"
