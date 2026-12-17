# Budget Tracker

A personal budget tracker written in Python with a [Streamlit](https://streamlit.io) web interface.
You can record income and expenses, set spending limits per category, and see at a glance
whether you are over budget.

Built as the semester project for the **Programming Lab (Python)** course to show
object-oriented design, encapsulation, inheritance, custom exceptions, persistence and unit testing.

## Features

- Add **income** and **expense** transactions with category, description and date
- Delete transactions
- See total income, total expenses and current **balance**
- Set a **budget limit** per category, with a progress bar
- **Warning** when a budget is exceeded
- **Bar chart** of spending by category
- Data is **saved automatically** to `data.json` and loaded on the next start
- Invalid input (amount ≤ 0, empty category, limit ≤ 0) shows a friendly error instead of crashing

## Project structure

```
PythonProject1/
├── main.py                # Entry point – starts the Streamlit app
├── app.py                 # UI layer (Streamlit) – input & display only
├── budget/                # Core package – no UI code in here
│   ├── transaction.py     # Transaction (abstract), Income, Expense  -> models
│   ├── budget.py          # Budget (limit per category)              -> model
│   ├── manager.py         # BudgetManager (business logic, save/load) -> service
│   └── exceptions.py      # BudgetError and its subclasses
├── tests/                 # pytest unit + integration tests
│   ├── test_transaction.py
│   ├── test_budget.py
│   └── test_manager.py
├── pyproject.toml         # Project metadata and pytest settings
├── requirements.txt       # Dependencies
└── README.md
```

## Class design

```
              Transaction (ABC)            Budget
              - amount, category,          - category, limit
                description, date          + remaining(spent)
              + apply(balance)  [abstract] + is_exceeded(spent)
              + to_dict()                        ^
                ^          ^                     | has many (dict by category)
                |          |                     |
             Income     Expense            BudgetManager
          apply: +amount  apply: -amount   - _transactions: list[Transaction]
                                           - _budgets: dict[str, Budget]
                                           + add_transaction(), delete_transaction()
                                           + set_budget(), get_balance(), get_warnings()
                                           + save(path), load(path)

  BudgetError ─┬─ InvalidAmountError
               └─ EmptyCategoryError
```

| OOP concept | Where it is used |
|---|---|
| **Abstraction** | `Transaction` is an abstract base class with the abstract method `apply()` |
| **Inheritance** | `Income` and `Expense` inherit shared data from `Transaction` |
| **Polymorphism** | `get_balance()` calls `apply()` without checking the type |
| **Encapsulation** | Private attributes (`_amount`, `_limit`) with `@property`; the limit setter validates |
| **Composition** | `BudgetManager` owns the transactions and budgets |
| **Custom exceptions** | One base class `BudgetError` so the UI can catch all errors with one `except` |

## Setup

Requires **Python 3.10+**.

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/budget-tracker.git
cd budget-tracker

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Run the app

```bash
python main.py          # or: streamlit run app.py
```

In PyCharm, choose the **Budget Tracker** run configuration (or right-click `main.py` → Run).
Do not run files inside `budget/` directly: they are a package and must be imported, not started.

The app opens in your browser at `http://localhost:8501`.
`data.json` is created automatically after the first transaction.

## Run the tests

```bash
pytest                                     # run all tests
pytest --cov=budget --cov-report=term-missing   # with coverage report
```

There are 30 tests covering the core package (about 98% line coverage):

- **Unit tests** for each class: correct calculations, validation of amounts and limits,
  edge cases (0, negative values, exactly at the limit, empty / whitespace categories),
  read-only properties and the abstract base class.
- **Integration test**: save to a real JSON file, load it into a new manager, and check
  that all data is identical.

The Streamlit UI is kept thin on purpose, so the logic can be tested without a browser.

## Possible extensions

- Filter transactions by month
- Edit existing transactions
- Recurring transactions (e.g. monthly rent)
- Export to CSV
