#page that sees on the browser builded with stream lit/ takes what the user types passes it to the BudgetManager
from pathlib import Path # for files
import streamlit as st # stream lit is the library that makes the webpage
from budget.exceptions import BudgetError # to load errors
from budget.manager import BudgetManager

FILE = Path(__file__).parent / "data.json"
CATEGORIES = ["Food", "Transport", "Rent", "Shopping", "Fun", "Salary", "Other"]

if "manager" not in st.session_state:
    st.session_state.manager = BudgetManager()
    st.session_state.manager.load(FILE)
manager = st.session_state.manager
st.title("My Budget Tracker")

st.sidebar.header("Add transaction")
kind = st.sidebar.radio("Type", ["expense", "income"])
amount = st.sidebar.number_input("Amount (€)", min_value=0.0, step=1.0)
category = st.sidebar.selectbox("Category", CATEGORIES)
description = st.sidebar.text_input("Description")
day = st.sidebar.date_input("Date")

if st.sidebar.button("Add"): # to add transaction
    try:
        manager.add_transaction(kind, amount, category, description, day)
        manager.save(FILE)  # save after every change, so nothing is lost
        st.sidebar.success("Added!")
    except BudgetError as e:
        # Our custom exceptions become a red message instead of a crash.
        st.sidebar.error(str(e))

st.sidebar.header("Set budget")
budget_category = st.sidebar.selectbox("Budget category", CATEGORIES)
limit = st.sidebar.number_input("Limit (€)", min_value=0.0, step=10.0) #  user can set budget

if st.sidebar.button("Save budget"):
    try:
        manager.set_budget(budget_category, limit)
        manager.save(FILE)   # save budget
        st.sidebar.success("Budget saved!")
    except BudgetError as e:
        st.sidebar.error(str(e))
# ----- Summary numbers -----
col1, col2, col3 = st.columns(3)
col1.metric("Income", f"{manager.get_total_income():.2f} €")
col2.metric("Expenses", f"{manager.get_total_expenses():.2f} €")
col3.metric("Balance", f"{manager.get_balance():.2f} €")

for warning in manager.get_warnings():
    st.warning(warning)
# ----- Transaction table + delete -----
st.subheader("Transactions")
if manager.transactions:
    st.table([t.to_dict() for t in manager.transactions])
    index = st.selectbox(
        "Delete a transaction",
        range(len(manager.transactions)),
        format_func=lambda i: str(manager.transactions[i]),  # uses __str__
    )
    if st.button("Delete"):
        manager.delete_transaction(index)
        manager.save(FILE)
        st.rerun()  # redraw the page immediately with the updated list
else:
    st.info("No transactions yet")
# ----- Budget progress bars -----
st.subheader("Budgets")
for budget in manager.budgets:
    spent = manager.spent_in(budget.category)
    st.write(f"{budget.category}: {spent:.2f} € of {budget.limit:.2f} €")
    # Progress bar needs a value between 0 and 1, so cap it at 1.0.
    st.progress(min(spent / budget.limit, 1.0))

# ----- Chart -----
st.subheader("Spending by category")
spending = manager.spending_by_category()
if spending:
    st.bar_chart(spending)
