# importing abc,abstractmethod for making abstractclass
from abc import ABC, abstractmethod
from datetime import date # importing date for dates and errors

from budget.exceptions import InvalidAmountError

class Transaction(ABC): # transaction - parent class
    def __init__(self, amount: float, category: str,
                 description: str = "", day: date | None = None) -> None: # checking whether the amount is 0
        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than 0") # if not error
        self._amount = amount
        self._category = category            # saving data
        self._description = description
        self._date = day or date.today()

    @property #properties
    def amount(self) -> float: #amount = money
        return self._amount

    @property
    def category(self) -> str: # cate = what uses eg food
        return self._category

    @property
    def description(self) -> str: # des eg lunch with friends
        return self._description

    @property
    def date(self) -> date: # date of spending
        return self._date

    @abstractmethod
    def apply(self, balance: float) -> float: #making new balance
        pass

    def to_dict(self) -> dict:
        return {
            "type": self.__class__.__name__.lower(),
            "amount": self._amount,
            "category": self._category, # returns the tranasaction into a dictionary so i can save to text file
            "description": self._description,
            "date": self._date.isoformat(),
        }

    def __str__(self) -> str:
        return f"{self._date} | {self._category} | {self._amount:.2f} €" # shows transaction to the user

    def __repr__(self) -> str:
        return (f"{self.__class__.__name__}(amount={self._amount!r}, "
                f"category={self._category!r}, date={self._date!r})") # for debugging

class Income(Transaction):#inherits from transaction
    def apply(self, balance: float) -> float:#adds money
        return balance + self._amount

class Expense(Transaction):
    def apply(self, balance: float) -> float:  # same but subtracts
        # same but subtracts:
        return balance - self._amount
