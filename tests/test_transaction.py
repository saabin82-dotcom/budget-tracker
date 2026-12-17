"""Unit tests for Transaction, Income and Expense."""

from datetime import date

import pytest

from budget.exceptions import InvalidAmountError
from budget.transaction import Expense, Income, Transaction


def test_income_increases_balance():
    assert Income(100, "Salary").apply(50) == 150


def test_expense_decreases_balance():
    assert Expense(30, "Food").apply(100) == 70


@pytest.mark.parametrize("bad_amount", [0, -5, -0.01])
def test_amount_must_be_positive(bad_amount):
    # Edge cases: zero and negative amounts are rejected.
    with pytest.raises(InvalidAmountError):
        Expense(bad_amount, "Food")


def test_transaction_is_abstract():
    # The base class cannot be created directly.
    with pytest.raises(TypeError):
        Transaction(10, "Food")


def test_date_defaults_to_today():
    assert Expense(10, "Food").date == date.today()


def test_to_dict_contains_type_and_iso_date():
    t = Income(2000, "Salary", "December", date(2026, 12, 1))
    assert t.to_dict() == {
        "type": "income",
        "amount": 2000,
        "category": "Salary",
        "description": "December",
        "date": "2026-12-01",
    }


def test_properties_are_read_only():
    t = Expense(10, "Food")
    with pytest.raises(AttributeError):
        t.amount = 999


def test_str_format():
    t = Expense(12.5, "Food", day=date(2026, 12, 17))
    assert str(t) == "2026-12-17 | Food | 12.50 €"
