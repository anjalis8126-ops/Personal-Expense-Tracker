import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

FILE_NAME = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "expenses.csv"
)

COLUMNS = ["Date", "Category", "Description", "Amount"]

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.main {
    background-color: #F1F5F9;
}
.block-container {
    padding-top: 2rem;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}
h1 {
    color: #1E3A8A;
}
/* Dashboard and Budget metric cards */
[data-testid="stMetric"] {
    background-color: #ffffff !important;
    padding: 22px !important;
    border-radius: 15px !important;
    border: 1px solid #e2e8f0 !important;
}

/* Metric numbers */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #111827 !important;
    font-weight: 700 !important;
}

/* Metric labels */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #374151 !important;
}

/* Input text */
input {
    color: #111827 !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- CSV FUNCTIONS ----------------

def initialize_file():
    if not os.path.exists(FILE_NAME) or os.path.getsize(FILE_NAME) == 0:
        pd.DataFrame(columns=COLUMNS).to_csv(FILE_NAME, index=False)


def load_data():
    initialize_file()
    df = pd.read_csv(FILE_NAME)

    for col in COLUMNS:
        if col not in df.columns:
            df[col] = None

    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
    return df[COLUMNS]


def save_data(df):
    df[COLUMNS].to_csv(FILE_NAME, index=False)


# ---------------- LOAD DATA ----------------

df = load_data()

# ---------------- HEADER ----------------

st.title("💰 Personal Expense Tracker")
st.caption("Manage your daily expenses smartly")

st.divider()

# ---------------- SIDEBAR ----------------

st.sidebar.title("⚙️ Navigation")

page = st.sidebar.radio(
    "Choose Section",
    [
        "Dashboard",
        "Add Expense",
        "Expense History",
        "Monthly Report",
        "Budget Tracker"
    ]
)

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.subheader("📊 Dashboard Overview")

    total = df["Amount"].sum()
    count = len(df)

    current_month = datetime.now().strftime("%Y-%m")

    monthly_total = df[
        df["Date"].astype(str).str.startswith(current_month)
    ]["Amount"].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Expenses", f"₹{total:,.2f}")
    col2.metric("Transactions", count)
    col3.metric("This Month", f"₹{monthly_total:,.2f}")

    st.divider()

    if not df.empty:

        st.subheader("📈 Category-wise Analysis")

        category_data = df.groupby("Category")["Amount"].sum()

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            fig, ax = plt.subplots()
            ax.pie(
                category_data,
                labels=category_data.index,
                autopct="%1.1f%%",
                startangle=90
            )
            ax.set_title("Expense Distribution")
            st.pyplot(fig)
            plt.close(fig)

        with chart_col2:
            st.bar_chart(category_data)

        st.subheader("🧾 Recent Transactions")
        st.dataframe(
            df.sort_values("Date", ascending=False).head(5),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No expenses available. Add your first expense!")


# ---------------- ADD EXPENSE ----------------

elif page == "Add Expense":

    st.subheader("➕ Add New Expense")

    with st.form("expense_form"):

        date = st.date_input("Expense Date", datetime.now())

        category = st.selectbox(
            "Category",
            ["Food", "Travel", "Shopping", "Bills", "Education", "Other"]
        )

        description = st.text_input("Description")

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            step=10.0
        )

        submitted = st.form_submit_button("Add Expense")

        if submitted:

            if not description.strip():
                st.error("Please enter a description.")

            else:

                new_expense = pd.DataFrame([{
                    "Date": date.strftime("%Y-%m-%d"),
                    "Category": category,
                    "Description": description.strip(),
                    "Amount": amount
                }])

                df = pd.concat([df, new_expense], ignore_index=True)
                save_data(df)

                st.success("Expense added successfully!")
                st.rerun()


# ---------------- EXPENSE HISTORY ----------------

elif page == "Expense History":

    st.subheader("📋 Expense History")

    if not df.empty:

        search = st.text_input("🔍 Search by description")

        categories = ["All"] + sorted(df["Category"].dropna().unique().tolist())

        selected_category = st.selectbox(
            "Filter by Category",
            categories
        )

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["Description"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        if selected_category != "All":
            filtered_df = filtered_df[
                filtered_df["Category"] == selected_category
            ]

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("✏️ Edit or Delete Expense")

        selected_index = st.selectbox(
            "Select Expense",
            filtered_df.index.tolist(),
            format_func=lambda i: (
                f"{filtered_df.loc[i, 'Date']} | "
                f"{filtered_df.loc[i, 'Description']} | "
                f"₹{filtered_df.loc[i, 'Amount']:.2f}"
            )
        )

        selected_expense = df.loc[selected_index]

        with st.form("edit_form"):

            edit_date = st.date_input(
                "Date",
                value=pd.to_datetime(selected_expense["Date"]).date()
            )

            categories_list = [
                "Food", "Travel", "Shopping",
                "Bills", "Education", "Other"
            ]

            old_category = selected_expense["Category"]

            if old_category not in categories_list:
                categories_list.append(old_category)

            edit_category = st.selectbox(
                "Category",
                categories_list,
                index=categories_list.index(old_category)
            )

            edit_description = st.text_input(
                "Description",
                value=selected_expense["Description"]
            )

            edit_amount = st.number_input(
                "Amount",
                min_value=0.01,
                value=max(float(selected_expense["Amount"]), 0.01)
            )

            update = st.form_submit_button("Update Expense")

            if update:

                if not edit_description.strip():
                    st.error("Description cannot be empty.")

                else:

                    df.loc[selected_index] = [
                        edit_date.strftime("%Y-%m-%d"),
                        edit_category,
                        edit_description.strip(),
                        edit_amount
                    ]

                    save_data(df)
                    st.success("Expense updated!")
                    st.rerun()

        if st.button("🗑️ Delete Selected Expense"):

            df = df.drop(index=selected_index).reset_index(drop=True)
            save_data(df)

            st.success("Expense deleted!")
            st.rerun()

    else:
        st.info("No expenses found.")


# ---------------- MONTHLY REPORT ----------------

elif page == "Monthly Report":

    st.subheader("📅 Monthly Expense Report")

    if not df.empty:

        df["Month"] = pd.to_datetime(
            df["Date"]
        ).dt.strftime("%Y-%m")

        monthly_data = df.groupby("Month")["Amount"].sum()

        st.bar_chart(monthly_data)

        st.dataframe(
            monthly_data.reset_index().rename(
                columns={"Amount": "Total Expenses"}
            ),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No monthly data available.")


# ---------------- BUDGET TRACKER ----------------

elif page == "Budget Tracker":

    st.subheader("💳 Monthly Budget Tracker")

    budget = st.number_input(
        "Set Your Monthly Budget (₹)",
        min_value=1.0,
        value=10000.0,
        step=500.0
    )

    current_month = datetime.now().strftime("%Y-%m")

    monthly_total = df[
        df["Date"].astype(str).str.startswith(current_month)
    ]["Amount"].sum()

    remaining = budget - monthly_total

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Budget", f"₹{budget:,.2f}")
    col2.metric("Spent", f"₹{monthly_total:,.2f}")
    col3.metric("Remaining", f"₹{remaining:,.2f}")

    progress = min(monthly_total / budget, 1.0)

    st.progress(progress)

    if monthly_total > budget:
        st.error("⚠️ Your monthly budget has been exceeded!")

    else:
        st.success("You are within your monthly budget!")

    st.caption("Budget is applied to the current calendar month.")


# ---------------- EXPORT REPORT ----------------

st.sidebar.divider()

if not df.empty:

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.sidebar.download_button(
        "📥 Export Expense Report",
        data=csv_data,
        file_name="Expense_Report.csv",
        mime="text/csv"
    )

st.sidebar.caption("Personal Expense Tracker | Python Project")