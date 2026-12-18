class BudgetError(Exception):
    pass
class InvalidAmountError(BudgetError):
    pass
class EmptyCategoryError(BudgetError):
    pass