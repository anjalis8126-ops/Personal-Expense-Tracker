import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

FILE_NAME = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "expenses.csv"
)

editing_index = None


# Initialize CSV
def initialize_file():

    if not os.path.exists(FILE_NAME) or os.path.getsize(FILE_NAME) == 0:

        with open(FILE_NAME, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "Date", "Category", "Description", "Amount"
            ])


# Read CSV
def get_expenses():

    with open(FILE_NAME, "r", newline="") as file:

        return list(csv.DictReader(file))


# Save CSV
def save_expenses(expenses):

    with open(FILE_NAME, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["Date", "Category", "Description", "Amount"]
        )

        writer.writeheader()
        writer.writerows(expenses)


# Main Window
root = tk.Tk()

root.title("Personal Expense Tracker")
root.geometry("1200x750")
root.state("zoomed")
root.configure(bg="#F1F5F9")
# Scrollable Main Window

main_container = tk.Frame(root)
main_container.pack(fill="both", expand=True)

canvas = tk.Canvas(
    main_container,
    bg="#F1F5F9",
    highlightthickness=0
)

scrollbar = ttk.Scrollbar(
    main_container,
    orient="vertical",
    command=canvas.yview
)

content_frame = tk.Frame(
    canvas,
    bg="#F1F5F9"
)

content_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

window_id = canvas.create_window(
    (0, 0),
    window=content_frame,
    anchor="nw"
)

canvas.configure(
    yscrollcommand=scrollbar.set
)

canvas.pack(side="left", fill="both", expand=True)

scrollbar.pack(side="right", fill="y")

canvas.bind(
    "<Configure>",
    lambda e: canvas.itemconfig(
        window_id,
        width=e.width
    )
)

# Mouse Wheel Scrolling

def on_mousewheel(event):
    canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )

canvas.bind_all("<MouseWheel>", on_mousewheel)


# Heading
tk.Label(
    content_frame,
    text="PERSONAL EXPENSE TRACKER",
    font=("Arial", 25, "bold"),
    bg="#F1F5F9",
    fg="#1E3A8A"
).pack(pady=15)


tk.Label(
    content_frame,
    text="Manage Your Daily Expenses Smartly",
    font=("Arial", 12),
    bg="#F1F5F9",
    fg="#64748B"
).pack()


# Dashboard
cards = tk.Frame(content_frame, bg="#F1F5F9")
cards.pack(fill="x", padx=30, pady=20)

total_label = tk.Label(
    cards,
    text="₹0",
    font=("Arial", 22, "bold"),
    fg="#2563EB",
    bg="white",
    width=22,
    height=3
)
total_label.grid(row=0, column=0, padx=10)

count_label = tk.Label(
    cards,
    text="0",
    font=("Arial", 22, "bold"),
    fg="#16A34A",
    bg="white",
    width=22,
    height=3
)
count_label.grid(row=0, column=1, padx=10)


# Expense Form
form = tk.LabelFrame(
    content_frame,
    text=" Add / Edit Expense ",
    font=("Arial", 14, "bold"),
    bg="white",
    padx=15,
    pady=15
)

form.pack(fill="x", padx=30, pady=10)


date_entry = tk.Entry(form, font=("Arial", 11))

category_entry = ttk.Combobox(
    form,
    values=[
        "Food", "Travel", "Shopping",
        "Bills", "Education", "Other"
    ],
    font=("Arial", 11)
)

description_entry = tk.Entry(form, font=("Arial", 11))

amount_entry = tk.Entry(form, font=("Arial", 11))


fields = [
    ("Date (YYYY-MM-DD)", date_entry),
    ("Category", category_entry),
    ("Description", description_entry),
    ("Amount (₹)", amount_entry)
]


for i, (label, widget) in enumerate(fields):

    tk.Label(
        form,
        text=label,
        bg="white",
        font=("Arial", 10, "bold")
    ).grid(row=0, column=i, padx=10, pady=5)

    widget.grid(row=1, column=i, padx=10, pady=5)


date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))


# Expense Table
table_frame = tk.LabelFrame(
    content_frame,
    text=" Expense History ",
    font=("Arial", 14, "bold"),
    bg="white",
    padx=10,
    pady=10
)

table_frame.pack(fill="both", expand=True, padx=30, pady=10)


columns = ("Date", "Category", "Description", "Amount")

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=8
)


for col in columns:

    tree.heading(col, text=col)
    tree.column(col, width=180, anchor="center")


tree.pack(fill="both", expand=True)

# Search Expense

search_frame = tk.Frame(content_frame, bg="#F1F5F9")
search_frame.pack(pady=10)

search_entry = tk.Entry(search_frame, font=("Arial", 11), width=25)
search_entry.pack(side="left", padx=5)

search_entry.insert(0, "Search description...")

tk.Button(
    search_frame,
    text="SEARCH",
    command=lambda: search_expense(),
    bg="#2563EB",
    fg="white"
).pack(side="left", padx=5)

tk.Button(
    search_frame,
    text="SHOW ALL",
    command=lambda: refresh_dashboard(),
    bg="#64748B",
    fg="white"
).pack(side="left", padx=5)

# Search Expense

search_frame = tk.Frame(content_frame, bg="#F1F5F9")
search_frame.pack(pady=10)

search_entry = tk.Entry(search_frame, font=("Arial", 11), width=25)
search_entry.pack(side="left", padx=5)

tk.Button(
    search_frame,
    text="SEARCH",
    command=lambda: search_expense(),
    bg="#2563EB",
    fg="white"
).pack(side="left", padx=5)

tk.Button(
    search_frame,
    text="SHOW ALL",
    command=lambda: refresh_dashboard(),
    bg="#64748B",
    fg="white"
).pack(side="left", padx=5)

# Filter Section
filter_frame = tk.Frame(content_frame, bg="#F1F5F9")
filter_frame.pack(pady=10)


tk.Label(
    filter_frame,
    text="Filter Category:",
    bg="#F1F5F9",
    font=("Arial", 11, "bold")
).pack(side="left", padx=5)


filter_box = ttk.Combobox(
    filter_frame,
    values=[
        "All", "Food", "Travel", "Shopping",
        "Bills", "Education", "Other"
    ],
    state="readonly",
    width=15
)

filter_box.set("All")
filter_box.pack(side="left", padx=5)


# Category Summary
summary_label = tk.Label(
    content_frame,
    text="Category Summary",
    font=("Arial", 11, "bold"),
    bg="#F1F5F9",
    fg="#334155"
)

summary_label.pack(pady=5)


# Pie Chart Section

chart_frame = tk.LabelFrame(
    content_frame,
    text=" Expense Analysis ",
    font=("Arial", 13, "bold"),
    bg="white"
)

chart_frame.pack(fill="x", padx=30, pady=10)

figure = Figure(figsize=(9, 5), dpi=100)

ax = figure.add_subplot(111)

pie_canvas = FigureCanvasTkAgg(
    figure,
    master=chart_frame
)

pie_canvas.get_tk_widget().pack(
    fill="both",
    expand=True
)
# Monthly Expense Report

monthly_frame = tk.LabelFrame(
    content_frame,
    text=" Monthly Expense Report ",
    font=("Arial", 13, "bold"),
    bg="white",
    padx=15,
    pady=10
)

monthly_frame.pack(fill="x", padx=30, pady=10)

monthly_label = tk.Label(
    monthly_frame,
    text="Monthly Report will appear here",
    font=("Arial", 12),
    bg="white",
    fg="#1E3A8A"
)

monthly_label.pack(pady=10)

# Clear Form
def clear_form():

    global editing_index

    editing_index = None

    date_entry.delete(0, tk.END)
    date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

    category_entry.set("")

    description_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)



def draw_chart(summary):

    ax.clear()

    if not summary:

        ax.text(
            0.5, 0.5,
            "No expense data available",
            ha="center",
            va="center"
        )

        ax.axis("off")

    else:

        categories = list(summary.keys())
        amounts = list(summary.values())

        ax.pie(
            amounts,
            labels=categories,
            autopct="%1.1f%%",
            startangle=90
        )

        ax.set_title("Category-wise Expense Distribution")

    figure.tight_layout()
    pie_canvas.draw()

    # Monthly Budget

budget_frame = tk.LabelFrame(
    content_frame,
    text=" Monthly Budget ",
    font=("Arial", 13, "bold"),
    bg="white",
    padx=15,
    pady=10
)

budget_frame.pack(fill="x", padx=30, pady=10)

budget_entry = tk.Entry(budget_frame, font=("Arial", 11))
budget_entry.pack(side="left", padx=10)

budget_entry.insert(0, "10000")

budget_label = tk.Label(
    budget_frame,
    text="Monthly Budget: ₹10000",
    bg="white",
    font=("Arial", 11, "bold")
)

budget_label.pack(side="left", padx=10)



# Refresh Dashboard
def check_budget():

    try:
        budget = float(budget_entry.get())

        if budget <= 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Budget",
            "Enter a valid positive budget!"
        )
        return

    current_month = datetime.now().strftime("%Y-%m")

    expenses = get_expenses()

    monthly_total = sum(
        float(expense["Amount"])
        for expense in expenses
        if expense["Date"].startswith(current_month)
    )

    budget_label.config(
        text=f"Monthly Budget: ₹{budget:.2f} | Spent: ₹{monthly_total:.2f}"
    )

    if monthly_total > budget:
        messagebox.showwarning(
            "Budget Exceeded",
            "Your monthly budget has been exceeded!"
        )
    else:
        messagebox.showinfo(
            "Budget Status",
            f"Remaining Budget: ₹{budget - monthly_total:.2f}"
        )

def refresh_dashboard():

    expenses = get_expenses()

    for item in tree.get_children():
        tree.delete(item)

    total = 0
    summary = {}

    selected = filter_box.get()

    for index, expense in enumerate(expenses):

        amount = float(expense["Amount"])

        category = expense["Category"]

        total += amount

        summary[category] = summary.get(category, 0) + amount

        if selected == "All" or category.lower() == selected.lower():

            tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    expense["Date"],
                    category,
                    expense["Description"],
                    f"₹{amount:.2f}"
                )
            )

    total_label.config(text=f"₹{total:.2f}")

    count_label.config(text=str(len(expenses)))

    if summary:

        text = " | ".join(
            f"{cat}: ₹{value:.2f}"
            for cat, value in summary.items()
        )

        summary_label.config(text="Category Summary: " + text)

    else:

        summary_label.config(text="No expenses available")

    draw_chart(summary)
    # Monthly Expense Report

    monthly_summary = {}

    for expense in expenses:

        month = expense["Date"][:7]

        amount = float(expense["Amount"])

        monthly_summary[month] = (
            monthly_summary.get(month, 0) + amount
        )

    if monthly_summary:

        report_text = " | ".join(
            f"{month}: ₹{total:.2f}"
            for month, total in sorted(monthly_summary.items())
        )

        monthly_label.config(
            text="Monthly Expenses: " + report_text
        )

    else:

        monthly_label.config(
            text="No monthly data available"
        )
# Search Function

def search_expense():

    keyword = search_entry.get().strip().lower()

    if not keyword or keyword == "search description...":
        messagebox.showwarning(
            "Search",
            "Please enter a description!"
        )
        return

    for item in tree.get_children():
        tree.delete(item)

    expenses = get_expenses()
    found = False

    for index, expense in enumerate(expenses):

        if keyword in expense["Description"].lower():

            tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    expense["Date"],
                    expense["Category"],
                    expense["Description"],
                    f"₹{float(expense['Amount']):.2f}"
                )
            )

            found = True

    if not found:
        messagebox.showinfo(
            "Search Result",
            "No matching expense found!"
        )
        # Export Expense Report

def export_report():

    expenses = get_expenses()

    if not expenses:
        messagebox.showwarning(
            "No Data",
            "No expenses available to export!"
        )
        return

    from tkinter import filedialog

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        initialfile="Expense_Report.csv"
    )

    if not file_path:
        return

    with open(file_path, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["Date", "Category", "Description", "Amount"]
        )

        writer.writeheader()
        writer.writerows(expenses)

    messagebox.showinfo(
        "Success",
        "Expense report exported successfully!"
    )

# Add Expense
def add_expense():

    date = date_entry.get().strip()
    category = category_entry.get().strip()
    description = description_entry.get().strip()
    amount = amount_entry.get().strip()

    if not all([date, category, description, amount]):

        messagebox.showerror("Error", "Please fill all fields!")
        return

    try:

        datetime.strptime(date, "%Y-%m-%d")

        amount = float(amount)

        if amount <= 0:
            raise ValueError

    except ValueError:

        messagebox.showerror(
            "Error",
            "Enter a valid date and positive amount!"
        )

        return

    expenses = get_expenses()

    expenses.append({
        "Date": date,
        "Category": category.title(),
        "Description": description,
        "Amount": str(amount)
    })

    save_expenses(expenses)

    messagebox.showinfo(
        "Success",
        "Expense added successfully!"
    )

    clear_form()
    refresh_dashboard()


# Select Expense
def select_expense(event):

    global editing_index

    selected = tree.selection()

    if not selected:
        return

    editing_index = int(selected[0])

    expense = get_expenses()[editing_index]

    clear_form()

    editing_index = int(selected[0])

    date_entry.delete(0, tk.END)
    date_entry.insert(0, expense["Date"])

    category_entry.set(expense["Category"])

    description_entry.insert(0, expense["Description"])

    amount_entry.insert(0, expense["Amount"])


tree.bind("<<TreeviewSelect>>", select_expense)


# Update Expense
def update_expense():

    global editing_index

    if editing_index is None:

        messagebox.showwarning(
            "Warning",
            "Please select an expense first!"
        )

        return

    date = date_entry.get().strip()
    category = category_entry.get().strip()
    description = description_entry.get().strip()
    amount = amount_entry.get().strip()

    if not all([date, category, description, amount]):

        messagebox.showerror("Error", "Fill all fields!")
        return

    try:

        datetime.strptime(date, "%Y-%m-%d")

        amount = float(amount)

        if amount <= 0:
            raise ValueError

    except ValueError:

        messagebox.showerror(
            "Error",
            "Enter a valid date and positive amount!"
        )

        return

    expenses = get_expenses()

    if editing_index >= len(expenses):
        messagebox.showerror("Error", "Expense not found!")
        return

    expenses[editing_index] = {
        "Date": date,
        "Category": category.title(),
        "Description": description,
        "Amount": str(amount)
    }

    save_expenses(expenses)

    messagebox.showinfo("Success", "Expense updated!")

    clear_form()
    refresh_dashboard()


# Delete Expense
def delete_expense():

    selected = tree.selection()

    if not selected:

        messagebox.showwarning(
            "Warning",
            "Select an expense to delete!"
        )

        return

    index = int(selected[0])

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this expense?"
    )

    if not confirm:
        return

    expenses = get_expenses()

    if index >= len(expenses):
        messagebox.showerror("Error", "Expense not found!")
        return

    expenses.pop(index)

    save_expenses(expenses)

    messagebox.showinfo("Success", "Expense deleted!")

    clear_form()
    refresh_dashboard()


# Buttons
button_frame = tk.Frame(content_frame, bg="#F1F5F9")
button_frame.pack(pady=10)


tk.Button(
    button_frame,
    text="ADD EXPENSE",
    command=add_expense,
    bg="#2563EB",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=15
).pack(side="left", padx=5)


tk.Button(
    button_frame,
    text="UPDATE SELECTED",
    command=update_expense,
    bg="#16A34A",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=15
).pack(side="left", padx=5)


tk.Button(
    button_frame,
    text="DELETE SELECTED",
    command=delete_expense,
    bg="#DC2626",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=15
).pack(side="left", padx=5)


tk.Button(
    button_frame,
    text="CLEAR FORM",
    command=clear_form,
    bg="#64748B",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=15
).pack(side="left", padx=5)

tk.Button(
    button_frame,
    text="EXPORT REPORT",
    command=export_report,
    bg="#7C3AED",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=15
).pack(side="left", padx=5)


tk.Button(
    filter_frame,
    text="Apply Filter",
    command=refresh_dashboard,
    bg="#16A34A",
    fg="white"
).pack(side="left", padx=10)

tk.Button(
    budget_frame,
    text="CHECK BUDGET",
    command=check_budget,
    bg="#2563EB",
    fg="white",
    font=("Arial", 10, "bold")
).pack(side="left", padx=10)


# Start Application
initialize_file()

filter_box.set("All")

refresh_dashboard()

root.mainloop()