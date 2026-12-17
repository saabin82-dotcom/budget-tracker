"""Unit and integration tests for BudgetManager."""

from datetime import date

import pytest

from budget.exceptions import BudgetError, EmptyCategoryError, InvalidAmountError
from budget.manager import BudgetManager
from budget.transaction import Expense, Income


@pytest.fixture
def manager():
    """A manager with one income and two expenses, reused by many tests."""
    m = BudgetManager()
    m.add_transaction("income", 2000, "Salary")
    m.add_transaction("expense", 150, "Food")
    m.add_transaction("expense", 50, "Food")
    return m


def test_add_creates_correct_subclass():
    m = BudgetManager()
    assert isinstance(m.add_transaction("income", 10, "Salary"), Income)
    assert isinstance(m.add_transaction("expense", 10, "Food"), Expense)


def test_totals_and_balance(manager):
    assert manager.get_total_income() == 2000
    assert manager.get_total_expenses() == 200
    assert manager.get_balance() == 1800


def test_empty_manager_has_zero_balance():
    assert BudgetManager().get_balance() == 0


@pytest.mark.parametrize("category", ["", "   "])
def test_empty_category_rejected(category):
    with pytest.raises(EmptyCategoryError):
        BudgetManager().add_transaction("expense", 10, category)


def test_invalid_amount_is_also_a_budget_error():
    # The UI catches BudgetError, so every custom error must inherit from it.
    with pytest.raises(BudgetError):
        BudgetManager().add_transaction("expense", 0, "Food")
    assert issubclass(InvalidAmountError, BudgetError)


def test_delete_transaction(manager):
    manager.delete_transaction(0)  # remove the income
    assert manager.get_total_income() == 0
    assert len(manager.transactions) == 2


def test_transactions_property_returns_copy(manager):
    manager.transactions.clear()  # only clears the copy
    assert len(manager.transactions) == 3


def test_spending_by_category_ignores_income(manager):
    assert manager.spending_by_category() == {"Food": 200}


def test_warning_when_budget_exceeded(manager):
    manager.set_budget("Food", 100)
    assert manager.get_warnings() == ["You went over your Food budget by 100.00 €"]


def test_no_warning_within_budget(manager):
    manager.set_budget("Food", 500)
    assert manager.get_warnings() == []


def test_set_budget_replaces_old_one(manager):
    manager.set_budget("Food", 100)
    manager.set_budget("Food", 300)
    assert len(manager.budgets) == 1
    assert manager.budgets[0].limit == 300


def test_save_and_load_round_trip(manager, tmp_path):
    # Integration test: save to a real file, then load into a new manager.
    manager.set_budget("Food", 100)
    path = tmp_path / "data.json"
    manager.save(path)

    loaded = BudgetManager()
    loaded.load(path)
    assert loaded.get_balance() == manager.get_balance()
    assert [t.to_dict() for t in loaded.transactions] == \
        [t.to_dict() for t in manager.transactions]
    assert loaded.budgets[0].limit == 100
    assert isinstance(loaded.transactions[0].date, date)


def test_load_missing_file_does_nothing(tmp_path):
    m = BudgetManager()
    m.load(tmp_path / "does_not_exist.json")
    assert m.transactions == []
