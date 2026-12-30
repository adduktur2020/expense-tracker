from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st


DATA_FILE = Path(__file__).with_name("expenses.csv")
COLUMNS = ["Date", "Category", "Amount", "Note"]

st.set_page_config(page_title="Personal Expense Tracker", page_icon="💸")
st.title("Personal Expense Tracker")
st.write("Add an expense below to keep track of your spending.")

with st.form("expense_form"):
    expense_date = st.date_input("Date", value=date.today())
    category = st.text_input("Category", placeholder="For example, Food or Transport")
    amount = st.number_input("Amount", min_value=0.01, step=0.01, format="%.2f")
    note = st.text_input("Note (optional)")
    submitted = st.form_submit_button("Add expense")

if submitted:
    category = category.strip()
    if not category:
        st.error("Please enter a category.")
    else:
        new_expense = pd.DataFrame(
            [[expense_date.isoformat(), category, amount, note.strip()]],
            columns=COLUMNS,
        )
        if DATA_FILE.exists():
            expenses = pd.read_csv(DATA_FILE)
            expenses = pd.concat([expenses, new_expense], ignore_index=True)
        else:
            expenses = new_expense

        expenses.to_csv(DATA_FILE, index=False)
        st.success("Expense added.")

st.header("Expense summary")
if DATA_FILE.exists():
    expenses = pd.read_csv(DATA_FILE)
else:
    expenses = pd.DataFrame(columns=COLUMNS)

if expenses.empty:
    st.info("No expenses yet. Add your first expense using the form above.")
else:
    # Build the sidebar category filter from existing categories.
    # Leaving the selection empty shows all categories (and avoids hiding
    # newly added categories on the next rerun).
    categories = sorted(expenses["Category"].dropna().unique())
    st.sidebar.header("Filters")
    selected_categories = st.sidebar.multiselect(
        "Filter by category",
        options=categories,
        placeholder="All categories",
    )

    if selected_categories:
        filtered_expenses = expenses[expenses["Category"].isin(selected_categories)]
    else:
        filtered_expenses = expenses

    if filtered_expenses.empty:
        st.info("No expenses match the selected categories.")
    else:
        st.dataframe(filtered_expenses, use_container_width=True, hide_index=True)

        # Convert the displayed (possibly filtered) expenses to UTF-8 CSV bytes for download.
        csv_data = filtered_expenses.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download expenses as CSV",
            data=csv_data,
            file_name="expenses.csv",
            mime="text/csv",
        )

        st.subheader("Spending by category")
        spending_by_category = (
            filtered_expenses.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
        )
        st.bar_chart(spending_by_category)
