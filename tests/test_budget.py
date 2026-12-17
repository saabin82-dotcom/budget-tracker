"""Unit tests for the Budget class."""

import pytest

from budget.budget import Budget
from budget.exceptions import InvalidAmountError


def test_remaining():
    assert Budget("Food", 100).remaining(30) == 70


def test_not_exceeded_when_exactly_at_limit():
    # Edge case: spending exactly the limit is still OK.
    assert Budget("Food", 100).is_exceeded(100) is False


def test_exceeded_when_over_limit():
    assert Budget("Food", 100).is_exceeded(100.01) is True


@pytest.mark.parametrize("bad_limit", [0, -50])
def test_limit_must_be_positive(bad_limit):
    with pytest.raises(InvalidAmountError):
        Budget("Food", bad_limit)


def test_limit_setter_validates_later_changes():
    b = Budget("Food", 100)
    with pytest.raises(InvalidAmountError):
        b.limit = 0
    assert b.limit == 100  # old value kept after the failed change
