#!/usr/bin/python
"""A module that handles expenses and save in a json file"""

# console.py
from models import Tracker, parse_date
from datetime import date
from pathlib import Path

tracker = Tracker()


# -------------------- Table Printer -------------------- #
def print_table(rows, headers):
    if not rows:
        print("No data found.")
        return
    col_widths = [len(h) for h in headers]
    for r in rows:
        for i, cell in enumerate(r):
            col_widths[i] = max(col_widths[i], len(str(cell)))
    sep = "  "
    print(sep.join(h.ljust(col_widths[i]) for i, h in enumerate(headers)))
    print("-" * (sum(col_widths) + len(sep) * (len(headers) - 1)))
    for r in rows:
        print(sep.join(str(r[i]).ljust(col_widths[i]) for i in range(len(headers))))


# -------------------- CLI Functions -------------------- #
def add_expense():
    try:
        amount = float(input("Amount: "))
        category = input("Category: ")
        dt_input = input("Date (YYYY-MM-DD) [leave blank for today]: ")
        dt = parse_date(dt_input) if dt_input else date.today()
        description = input("Description (optional): ")
        tracker.add_expense(amount, category, dt, description)
        print(f"✅ Added: {amount:.2f} | {category} | {dt} | {description or '-'}")
    except Exception as e:
        print("Error:", e)


def view_expenses():
    sort_choice = input("Sort by 'date' or 'amount' [date]: ").strip().lower() or "date"
    expenses = tracker.list_expenses(sort_by=sort_choice)
    rows = [[e.amount, e.category, e.date, e.description or "-"] for e in expenses]
    print_table(rows, ["Amount", "Category", "Date", "Description"])


def search_expenses():
    category = input("Category to search (leave blank for all): ")
    start = input("Start date YYYY-MM-DD (optional): ")
    end = input("End date YYYY-MM-DD (optional): ")
    start_date = parse_date(start) if start else None
    end_date = parse_date(end) if end else None
    results = tracker.filter_expenses(category or None, start_date, end_date)
    rows = [[e.amount, e.category, e.date, e.description or "-"] for e in results]
    print_table(rows, ["Amount", "Category", "Date", "Description"])


def report_expenses():
    totals = tracker.report_totals_by_category()
    rows = [[cat, f"{amt:.2f}"] for cat, amt in totals.items()]
    print_table(rows, ["Category", "Total"])
    print("\n📊 Monthly Totals:")
    monthly = tracker.report_monthly_totals()
    mrows = [[m, f"{v:.2f}"] for m, v in monthly.items()]
    print_table(mrows, ["Month", "Total"])


def export_csv():
    path = input("Enter CSV file path (e.g., expenses.csv): ")
    tracker.export_csv(Path(path))
    print(f"✅ Exported data to {path}")


def set_budget():
    category = input("Category: ")
    try:
        amount = float(input("Monthly budget amount: "))
        tracker.set_budget(category, amount)
        print(f"✅ Set budget for '{category}' = {amount:.2f}")
    except Exception as e:
        print("Error:", e)


# -------------------- Main Menu -------------------- #
def main_menu():
    while True:
        print("\n=== Personal Expense Tracker ===")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Search Expenses")
        print("4. Summary Report")
        print("5. Export CSV")
        print("6. Set Budget")
        print("7. Exit")

        choice = input("Select an option (1-7): ").strip()
        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            search_expenses()
        elif choice == "4":
            report_expenses()
        elif choice == "5":
            export_csv()
        elif choice == "6":
            set_budget()
        elif choice == "7":
            print("Goodbye! 👋")
            break
        else:
            print("Invalid choice. Please enter a number 1-7.")


if __name__ == "__main__":
    main_menu()
