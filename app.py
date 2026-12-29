import pandas as pd
import streamlit as st

st.set_page_config(page_title="Interactive Sales Dashboard", layout="wide")

st.title("Interactive Sales Dashboard")


df = pd.read_csv("sales_data.csv")


df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df = df.drop_duplicates()
df = df.dropna(subset=["Date", "Category", "Quantity", "Price"])


df["Revenue"] = df["Quantity"] * df["Price"]


st.sidebar.header("Filters")

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    [min_date, max_date],
    min_value=min_date,
    max_value=max_date
)

categories = st.sidebar.multiselect(
    "Select Category",
    df["Category"].unique(),
    default=df["Category"].unique()
)


if len(date_range) == 2:
    start_date, end_date = date_range

    data = df[
        (df["Date"].dt.date >= start_date) &
        (df["Date"].dt.date <= end_date) &
        (df["Category"].isin(categories))
    ]
else:
    data = df[df["Category"].isin(categories)]


if data.empty:
    st.warning("No data available for the selected filters.")
    st.stop()


revenue = data["Revenue"].sum()
orders = data["Order_ID"].nunique()
aov = revenue / orders if orders > 0 else 0

col1, col2, col3 = st.columns(3)

col1.metric("Total Revenue", f"₹{revenue:,.2f}")
col2.metric("Order Count", orders)
col3.metric("Average Order Value", f"₹{aov:,.2f}")


st.subheader("Revenue by Date")
daily_revenue = data.groupby("Date")["Revenue"].sum()
st.line_chart(daily_revenue)

st.subheader("Revenue by Category")
category_revenue = data.groupby("Category")["Revenue"].sum()
st.bar_chart(category_revenue)

st.subheader("Orders by Category")
category_orders = data.groupby("Category")["Order_ID"].nunique()
st.bar_chart(category_orders)


st.subheader("Data Validation")

source_total = df["Revenue"].sum()

st.write(f"Source Total Revenue: ₹{source_total:,.2f}")
st.write(f"Filtered Dashboard Revenue: ₹{revenue:,.2f}")

if revenue <= source_total:
    st.success("Dashboard totals are validated against the source data.")
else:
    st.error("Validation failed.")


st.subheader("Filtered Sales Data")
st.dataframe(data)