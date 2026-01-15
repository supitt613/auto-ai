import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- Configuration ---
DATA_FILE = 'transactions.csv'

# --- Helper Functions ---
def load_transactions():
    """Loads transactions from the CSV file."""
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        # Ensure 'Date' column is datetime objects for proper sorting/filtering
        df['Date'] = pd.to_datetime(df['Date'])
        return df
    # Return an empty DataFrame with expected columns if file doesn't exist
    return pd.DataFrame(columns=['Date', 'Description', 'Amount', 'Type'])

def save_transactions(df):
    """Saves the DataFrame of transactions to the CSV file."""
    df.to_csv(DATA_FILE, index=False)

def add_transaction(date, description, amount, transaction_type):
    """Adds a new transaction to the data and saves it."""
    df = load_transactions()
    new_transaction = pd.DataFrame([{
        'Date': date,
        'Description': description,
        'Amount': amount,
        'Type': transaction_type
    }])
    df = pd.concat([df, new_transaction], ignore_index=True)
    save_transactions(df)
    st.success("交易已新增！")

# --- Streamlit App ---
st.set_page_config(page_title="日常記帳小工具", layout="wide")

st.title("💰 日常記帳小工具")

# --- Add Transaction Section ---
st.header("新增交易")
with st.form("transaction_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        date = st.date_input("日期", datetime.now())
        description = st.text_input("描述", placeholder="例如：午餐、薪水")
    with col2:
        amount = st.number_input("金額", min_value=0.01, format="%.2f")
        transaction_type = st.radio("類型", ("收入", "支出"))

    submitted = st.form_submit_button("新增交易")
    if submitted:
        add_transaction(date, description, amount, transaction_type)

# --- Display Transactions ---
st.header("所有交易")
transactions_df = load_transactions()

if transactions_df.empty:
    st.info("目前沒有任何交易記錄。")
else:
    # Sort by date descending for most recent first
    transactions_df = transactions_df.sort_values(by='Date', ascending=False)

    # Display dataframe
    st.dataframe(transactions_df.style.format({
        'Date': lambda t: t.strftime("%Y-%m-%d"), # Format date for display
        'Amount': "NT$ {:,.2f}".format # Format amount as currency
    }), use_container_width=True)

    # --- Summary ---
    st.header("總結")
    total_income = transactions_df[transactions_df['Type'] == '收入']['Amount'].sum()
    total_expense = transactions_df[transactions_df['Type'] == '支出']['Amount'].sum()
    net_balance = total_income - total_expense

    col_sum1, col_sum2, col_sum3 = st.columns(3)
    with col_sum1:
        st.metric(label="總收入", value=f"NT$ {total_income:,.2f}", delta_color="off")
    with col_sum2:
        st.metric(label="總支出", value=f"NT$ {total_expense:,.2f}", delta_color="off")
    with col_sum3:
        # Delta shows the net balance value itself, indicating overall financial status
        st.metric(label="淨餘額", value=f"NT$ {net_balance:,.2f}", delta=f"{net_balance:,.2f}", delta_color="normal")

    # --- Optional: Clear All Data ---
    st.markdown("---")
    st.subheader("管理選項")
    if st.button("清除所有交易數據", help="此操作將永久刪除所有交易記錄，無法復原。"):
        if os.path.exists(DATA_FILE):
            os.remove(DATA_FILE)
            st.warning("所有交易數據已清除！")
            st.experimental_rerun() # Rerun to reflect changes
        else:
            st.info("沒有數據可清除。")
