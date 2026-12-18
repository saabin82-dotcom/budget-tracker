# Budget Tracker
This is my budget tracker app for the Programming Lab (Python) course.
You can track your income and expenses and set limits for how much you want to spend.
It runs in the browser using Streamlit.
## Features
add income and expenses (amount, category, description, date)
delete a transaction
shows income, expenses and balance at the top
set a limit for a category, e.g. Food 100 euros, Transport 60 euros
shows a warning when you spend more than the limit
progress bar for each budget and a bar chart of spending per category
everything gets saved to data.json so it's still there when you open it again
if you enter a wrong amount (like 0) it shows an error instead of crashing
## Project structure
```
PythonProject1/
├── main.py          # start the app from here
├── app.py           # the Streamlit page (UI)
├── budget/          # all the classes and logic
│   ├── transaction.py
│   ├── budget.py
│   ├── manager.py
│   └── exceptions.py
├── tests/           # pytest tests
├── requirements.txt
└── README.md
```
## Classes
Transaction - abstract base class. every transaction has an amount, category, description and date 
Income - adds money to the balance
Expense - takes money away from the balance
Budget - the spending limit for one category
BudgetManager - stores all the transactions and budgets, calculates the balance and warnings, and saves/loads the json file
BudgetError - my own error class, InvalidAmountError and EmptyCategoryError inherit from it
OOP stuff I used: inheritance (Income/Expense from Transaction), polymorphism (each has its own apply() method),
encapsulation (private attributes with @property) and composition (BudgetManager has the transactions and budgets).
## Setup
You need Python 3.10 or newer.
```
git clone https://github.com/saabin82-dotcom/budget-tracker.git
cd budget-tracker
pip install -r requirements.txt
```
## Run the app
```
python main.py
```
or in PyCharm right-click main.py and click Run. It opens in the browser at http://localhost:8501.
Don't run the files inside budget/ directly, they only work when imported.

## Run the tests
```
pytest
```
There are 30 tests. They test the classes, the wrong inputs (like 0 or negative amounts)
and saving + loading the json file.

