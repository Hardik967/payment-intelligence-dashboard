import streamlit as st
import pandas as pd
import plotly.express as px
from utils import load_data

# --------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------

st.set_page_config(
    page_title="Payment Intelligence Dashboard",
    page_icon="💳",
    layout="wide"
)

# --------------------------------------------------------
# LOAD DATA
# --------------------------------------------------------

df = load_data()

# --------------------------------------------------------
# SIDEBAR
# --------------------------------------------------------

st.sidebar.title("Filters")

countries = st.sidebar.multiselect(
    "Country",
    sorted(df["Country"].unique())
)

months = st.sidebar.multiselect(
    "Month",
    sorted(df["Month"].unique())
)

status = st.sidebar.multiselect(
    "Invoice Status",
    ["Completed", "Cancelled"],
    default=["Completed", "Cancelled"]
)

# --------------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------------

filtered = df.copy()

if countries:
    filtered = filtered[
        filtered["Country"].isin(countries)
    ]

if months:
    filtered = filtered[
        filtered["Month"].isin(months)
    ]

if status:
    filtered = filtered[
        filtered["InvoiceStatus"].isin(status)
    ]

# --------------------------------------------------------
# KPIs
# --------------------------------------------------------

transactions = len(filtered)

completed = (
    filtered["InvoiceStatus"] == "Completed"
).sum()

cancelled = (
    filtered["InvoiceStatus"] == "Cancelled"
).sum()

revenue = filtered["Revenue"].sum()

refund = filtered["RefundAmount"].sum()

net = filtered["NetRevenue"].sum()

refund_rate = (
    cancelled / transactions * 100
    if transactions else 0
)

# --------------------------------------------------------
# TITLE
# --------------------------------------------------------

st.title("💳 Payment Intelligence Dashboard")

st.caption(
    "Receipts • Refunds • Reconciliation Analytics"
)

st.divider()

# --------------------------------------------------------
# KPI ROW
# --------------------------------------------------------

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Transactions",
    f"{transactions:,}"
)

c2.metric(
    "Revenue",
    f"£{revenue:,.0f}"
)

c3.metric(
    "Refund Amount",
    f"£{refund:,.0f}"
)

c4.metric(
    "Refund Rate",
    f"{refund_rate:.2f}%"
)

c5, c6 = st.columns(2)

c5.metric(
    "Net Revenue",
    f"£{net:,.0f}"
)

c6.metric(
    "Cancelled Orders",
    f"{cancelled:,}"
)

st.divider()

# ======================================================
# ROW 1
# ======================================================

left, right = st.columns(2)

# -----------------------------
# Monthly Revenue
# -----------------------------

with left:

    st.subheader("📈 Monthly Revenue")

    revenue_month = (
        filtered.groupby("Month")["Revenue"]
        .sum()
        .reset_index()
    )

    fig = px.line(
        revenue_month,
        x="Month",
        y="Revenue",
        markers=True
    )

    fig.update_layout(
        height=420,
        xaxis_title="Month",
        yaxis_title="Revenue (£)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# -----------------------------
# Monthly Refunds
# -----------------------------

with right:

    st.subheader("💸 Monthly Refunds")

    refund_month = (
        filtered.groupby("Month")["RefundAmount"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        refund_month,
        x="Month",
        y="RefundAmount",
        color="RefundAmount"
    )

    fig.update_layout(
        height=420,
        xaxis_title="Month",
        yaxis_title="Refund (£)",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# ======================================================
# ROW 2
# ======================================================

left, right = st.columns(2)

# -----------------------------
# Top Countries
# -----------------------------

with left:

    st.subheader("🌍 Top Countries")

    country = (
        filtered.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        country,
        x="Country",
        y="Revenue",
        color="Revenue"
    )

    fig.update_layout(
        height=450,
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# -----------------------------
# Invoice Status
# -----------------------------

with right:

    st.subheader("📦 Invoice Status")

    status = (
        filtered["InvoiceStatus"]
        .value_counts()
        .reset_index()
    )

    status.columns = [
        "Status",
        "Count"
    ]

    fig = px.pie(
        status,
        names="Status",
        values="Count",
        hole=0.45
    )

    fig.update_layout(
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# ======================================================
# ROW 3
# ======================================================

left, right = st.columns(2)

# ------------------------------------------------------
# TOP 10 PRODUCTS
# ------------------------------------------------------

with left:

    st.subheader("📦 Top 10 Products by Revenue")

    top_products = (
        filtered[filtered["InvoiceStatus"] == "Completed"]
        .groupby("Description")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        top_products,
        x="Revenue",
        y="Description",
        orientation="h",
        color="Revenue",
        color_continuous_scale="Viridis",
        text_auto=".2s"
    )

    fig.update_layout(
        height=500,
        yaxis_title="",
        showlegend=False,
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)


# ------------------------------------------------------
# TOP REFUNDED PRODUCTS
# ------------------------------------------------------

with right:

    st.subheader("🔄 Top Refunded Products")

    refund_products = (
        filtered[filtered["RefundFlag"] == "Refund"]
        .groupby("Description")["RefundAmount"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    if len(refund_products):

        fig = px.bar(
            refund_products,
            x="RefundAmount",
            y="Description",
            orientation="h",
            color="RefundAmount",
            color_continuous_scale="Reds",
            text_auto=".2s"
        )

        fig.update_layout(
            height=500,
            yaxis_title="",
            showlegend=False,
            coloraxis_showscale=False
        )

        st.plotly_chart(fig, use_container_width=True)

    else:

        st.info("No refunded products found.")

st.divider()

# ======================================================
# ROW 4
# ======================================================

left, right = st.columns(2)

# ------------------------------------------------------
# TOP CUSTOMERS
# ------------------------------------------------------

with left:

    st.subheader("👥 Top Customers")

    customers = (
        filtered[filtered["Customer ID"] != 0]
        .groupby("Customer ID")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    customers["Customer ID"] = customers["Customer ID"].astype(str)

    fig = px.bar(
        customers,
        x="Customer ID",
        y="Revenue",
        color="Revenue",
        color_continuous_scale="Blues",
        text_auto=".2s"
    )

    fig.update_layout(
        height=450,
        showlegend=False,
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------
# ORDER VALUE DISTRIBUTION
# ------------------------------------------------------

with right:

    st.subheader("💰 Order Value Distribution")

    fig = px.histogram(
        filtered,
        x="OrderValue",
        nbins=50,
        color_discrete_sequence=["#2E86DE"]
    )

    fig.update_layout(
        height=450,
        xaxis_title="Order Value (£)",
        yaxis_title="Number of Orders"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ======================================================
# BUSINESS SUMMARY
# ======================================================

st.subheader("📋 Business Summary")

summary = pd.DataFrame({
    "Metric": [
        "Total Transactions",
        "Completed Orders",
        "Cancelled Orders",
        "Refund Rate",
        "Revenue",
        "Refund Amount",
        "Net Revenue"
    ],
    "Value": [
        f"{transactions:,}",
        f"{completed:,}",
        f"{cancelled:,}",
        f"{refund_rate:.2f}%",
        f"£{revenue:,.2f}",
        f"£{refund:,.2f}",
        f"£{net:,.2f}"
    ]
})

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)

st.divider()

# ======================================================
# EXECUTIVE INSIGHTS
# ======================================================

st.subheader("📌 Executive Insights")

insight1, insight2, insight3 = st.columns(3)

with insight1:

    st.info(f"""
### Revenue

**Gross Revenue**

£{revenue:,.2f}

**Net Revenue**

£{net:,.2f}
""")

with insight2:

    st.warning(f"""
### Refund Analysis

Refund Count

{int(refund)}

Refund Rate

{refund_rate:.2f}%
""")

with insight3:

    st.success(f"""
### Orders

Completed

{completed:,}

Cancelled

{cancelled:,}
""")

st.divider()

# ======================================================
# RECONCILIATION SUMMARY
# ======================================================

st.subheader("✅ Reconciliation Summary")

gross = revenue
refund_total = refund
net_total = net

difference = gross - refund_total

recon_df = pd.DataFrame({

    "Metric":[
        "Gross Revenue",
        "Refund Amount",
        "Expected Net Revenue",
        "Actual Net Revenue"
    ],

    "Amount":[
        gross,
        refund_total,
        difference,
        net_total
    ]

})

fig = px.bar(

    recon_df,

    x="Metric",

    y="Amount",

    color="Metric",

    text_auto=".2s"

)

fig.update_layout(

    height=450,

    showlegend=False

)

st.plotly_chart(

    fig,

    use_container_width=True

)

st.divider()

# ======================================================
# DATA TABLE
# ======================================================

st.subheader("📄 Transaction Details")

search = st.text_input(

    "Search Product"

)

display_df = filtered.copy()

if search:

    display_df = display_df[
        display_df["Description"]
        .str.contains(
            search,
            case=False,
            na=False
        )
    ]

st.dataframe(
    display_df.head(500),
    use_container_width=True,
    height=450
)

st.info(
    f"Showing first 500 rows out of {len(display_df):,} records."
)

st.divider()

# ======================================================
# DOWNLOAD
# ======================================================


download_rows = display_df.head(50000)

csv = download_rows.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇ Download Filtered Dataset (First 50,000 Rows)",
    data=csv,
    file_name="Filtered_Data.csv",
    mime="text/csv"
)

st.divider()

# ======================================================
# PROJECT INFORMATION
# ======================================================

with st.expander("📘 About This Dashboard"):

    st.markdown("""

### Project

Receipts, Refunds & Reconciliation Analytics Dashboard

### Dataset

Online Retail II Dataset

### Built Using

- Python

- Streamlit

- Pandas

- Plotly

### Features

- KPI Dashboard

- Revenue Analytics

- Refund Analytics

- Reconciliation

- Country Analysis

- Product Analysis

- Customer Analysis

- CSV Export

- Search Functionality

""")

st.divider()

# ======================================================
# FOOTER
# ======================================================

st.caption(
    "© 2026 | Payment Intelligence Dashboard | PlaceMux Phase 2 Task 8"
)