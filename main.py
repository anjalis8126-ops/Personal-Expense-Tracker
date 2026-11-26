import csv
import os
from datetime import datetime

FILE_NAME = "expenses.csv"


# Initialize CSV File
def initialize_file():

    if not os.path.exists(FILE_NAME) or os.path.getsize(FILE_NAME) == 0:

        with open(FILE_NAME, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "Date",
                "Category",
                "Description",
                "Amount"
            ])


# Add New Expense
def add_expense():

    print("\n========== ADD NEW EXPENSE ==========")

    date = input("Enter date (YYYY-MM-DD) or press Enter for today: ")

    if date == "":
        date = datetime.now().strftime("%Y-%m-%d")

    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format!")
        return

    category = input("Enter category (Food, Travel, Shopping, etc.): ")

    if not category.strip():
        print("Category cannot be empty!")
        return

    description = input("Enter description: ")

    try:
        amount = float(input("Enter amount: "))

        if amount <= 0:
            print("Amount must be greater than zero!")
            return

    except ValueError:
        print("Please enter a valid amount!")
        return

    with open(FILE_NAME, "a", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            date,
            category.title(),
            description,
            amount
        ])

    print("\nExpense added successfully!")


# View All Expenses
def view_expenses():

    print("\n========== ALL EXPENSES ==========")

    with open(FILE_NAME, "r", newline="") as file:

        reader = csv.DictReader(file)

        expenses = list(reader)

        if not expenses:
            print("No expenses recorded yet!")
            return

        for expense in expenses:

            print("--------------------------------")

            print("Date:", expense["Date"])
            print("Category:", expense["Category"])
            print("Description:", expense["Description"])
            print("Amount: Rs.", expense["Amount"])

        print("--------------------------------")


# Filter Expenses by Category
def filter_expenses():

    print("\n========== FILTER EXPENSES ==========")

    search_category = input("Enter category to search: ")

    found = False

    with open(FILE_NAME, "r", newline="") as file:

        reader = csv.DictReader(file)

        for expense in reader:

            if expense["Category"].lower() == search_category.lower():

                print("--------------------------------")

                print("Date:", expense["Date"])
                print("Category:", expense["Category"])
                print("Description:", expense["Description"])
                print("Amount: Rs.", expense["Amount"])

                found = True

    if not found:
        print("No expenses found in this category!")


# Category-wise Summary
def category_summary():

    print("\n========== CATEGORY SUMMARY ==========")

    summary = {}

    with open(FILE_NAME, "r", newline="") as file:

        reader = csv.DictReader(file)

        for expense in reader:

            category = expense["Category"]
            amount = float(expense["Amount"])

            if category in summary:
                summary[category] += amount

            else:
                summary[category] = amount

    if not summary:
        print("No expense data available!")
        return

    for category, total in summary.items():

        print(category, ": Rs.", round(total, 2))


# Total Expenses
def total_expenses():

    total = 0

    with open(FILE_NAME, "r", newline="") as file:

        reader = csv.DictReader(file)

        for expense in reader:

            total += float(expense["Amount"])

    print("\nTotal Expenses: Rs.", round(total, 2))


# Main Menu
def main():

    initialize_file()

    while True:

        print("\n====================================")
        print("       PERSONAL EXPENSE TRACKER")
        print("====================================")

        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Filter Expenses by Category")
        print("4. Category-wise Summary")
        print("5. View Total Expenses")
        print("6. Exit")

        choice = input("\nEnter your choice (1-6): ")

        if choice == "1":

            add_expense()

        elif choice == "2":

            view_expenses()

        elif choice == "3":

            filter_expenses()

        elif choice == "4":

            category_summary()

        elif choice == "5":

            total_expenses()

        elif choice == "6":

            print("\nThank you for using Personal Expense Tracker!")
            break

        else:

            print("Invalid choice! Please try again.")


# Run Application
if __name__ == "__main__":

    main()