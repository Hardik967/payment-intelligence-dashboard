import pandas as pd
import streamlit as st

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data(show_spinner=False)
def load_data():
    """
    Load processed dataset
    """
    df = pd.read_csv(
        "data/processed_data.csv",
        parse_dates=["InvoiceDate"]
    )

    return df


# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------

def filter_dataframe(df, countries=None, months=None):

    filtered_df = df.copy()

    if countries:
        filtered_df = filtered_df[
            filtered_df["Country"].isin(countries)
        ]

    if months:
        filtered_df = filtered_df[
            filtered_df["Month"].isin(months)
        ]

    return filtered_df


# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------

def calculate_kpis(df):

    total_transactions = len(df)

    completed_orders = len(
        df[df["InvoiceStatus"] == "Completed"]
    )

    cancelled_orders = len(
        df[df["InvoiceStatus"] == "Cancelled"]
    )

    total_revenue = df["Revenue"].sum()

    refund_amount = df["RefundAmount"].sum()

    refund_count = len(
        df[df["RefundFlag"] == "Refund"]
    )

    refund_rate = (
        refund_count /
        total_transactions
        * 100
    ) if total_transactions else 0

    net_revenue = df["NetRevenue"].sum()

    avg_order_value = (
        total_revenue /
        completed_orders
    ) if completed_orders else 0

    return {

        "transactions": total_transactions,

        "completed_orders": completed_orders,

        "cancelled_orders": cancelled_orders,

        "revenue": total_revenue,

        "refund_amount": refund_amount,

        "refund_count": refund_count,

        "refund_rate": refund_rate,

        "net_revenue": net_revenue,

        "avg_order_value": avg_order_value

    }


# --------------------------------------------------
# FORMAT CURRENCY
# --------------------------------------------------

def format_currency(value):

    return f"£{value:,.2f}"


# --------------------------------------------------
# FORMAT NUMBER
# --------------------------------------------------

def format_number(value):

    return f"{value:,}"