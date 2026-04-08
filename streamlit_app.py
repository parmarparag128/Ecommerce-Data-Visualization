
import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="E-Commerce Sales Dashboard",
    layout="wide"
)

st.title("📊 E-Commerce Sales Dashboard")

# -----------------------------
# FILE UPLOAD
# -----------------------------
uploaded_file = st.file_uploader("Upload Sales CSV File", type=["csv"])

if uploaded_file:

    # Load dataset
    df = pd.read_csv(uploaded_file)

    # Convert date column
    df["Order Date"] = pd.to_datetime(df["Order Date"])

    # -----------------------------
    # SIDEBAR FILTERS
    # -----------------------------
    st.header("Filters")
    
    col1, col2, col3 = st.columns(3)

    with col1:
        selected_categories = st.multiselect(
        "Select Category",
        options=sorted(df["Category"].unique()),
        default=sorted(df["Category"].unique())
    )
    with col2:
        selected_regions = st.multiselect(
        "Select Region",
        options=sorted(df["Region"].unique()),
        default=sorted(df["Region"].unique())
    )
    with col3:
        min_date = df["Order Date"].min()
        max_date = df["Order Date"].max()

        date_range = st.date_input(
        "Select Date Range",
        [min_date, max_date],
        min_value=min_date,
        max_value=max_date
        )







    # -----------------------------
    # APPLY FILTERS
    # -----------------------------
    filtered_df = df[
        (df["Category"].isin(selected_categories)) &
        (df["Region"].isin(selected_regions))
    ]

    if len(date_range) == 2:
        start_date, end_date = date_range
        filtered_df = filtered_df[
            (filtered_df["Order Date"] >= pd.to_datetime(start_date)) &
            (filtered_df["Order Date"] <= pd.to_datetime(end_date))
        ]

    # -----------------------------
    # DATA PREVIEW
    # -----------------------------
    st.subheader("Dataset Preview")
    st.dataframe(filtered_df.head())

    # -----------------------------
    # KPI METRICS
    # -----------------------------
    total_sales = filtered_df["Sales"].sum()
    total_profit = filtered_df["Profit"].sum()
    total_quantity = filtered_df["Quantity"].sum()
    avg_order_value = filtered_df["Sales"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Sales", f"${total_sales:,.0f}")
    col2.metric("Total Profit", f"${total_profit:,.0f}")
    col3.metric("Total Quantity", int(total_quantity))
    col4.metric("Avg Order Value", f"${avg_order_value:,.2f}")

    # -----------------------------
    # SALES TREND
    # -----------------------------
    st.subheader("Sales Trend Over Time")

    sales_trend = (
        filtered_df
        .groupby("Order Date")["Sales"]
        .sum()
        .reset_index()
    )

    fig_line = px.line(
        sales_trend,
        x="Order Date",
        y="Sales",
        markers=True
    )

    st.plotly_chart(fig_line, use_container_width=True)

    # -----------------------------
    # CATEGORY & REGION CHARTS
    # -----------------------------
    col1, col2 = st.columns(2)

    category_sales = (
        filtered_df
        .groupby("Category")["Sales"]
        .sum()
        .reset_index()
    )

    fig_pie = px.pie(
        category_sales,
        values="Sales",
        names="Category",
        title="Sales by Category"
    )

    col1.plotly_chart(fig_pie, use_container_width=True)

    region_sales = (
        filtered_df
        .groupby("Region")["Sales"]
        .sum()
        .reset_index()
    )

    fig_bar = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        title="Sales by Region"
    )

    col2.plotly_chart(fig_bar, use_container_width=True)

    # -----------------------------
    # TOP PRODUCTS
    # -----------------------------
    st.subheader("Top Products by Sales")

    top_products = (
        filtered_df
        .groupby("Product Name")[["Sales", "Profit", "Quantity"]]
        .sum()
        .sort_values(by="Sales", ascending=False)
        .head(10)
    )

    st.dataframe(top_products)

else:
    st.info("Upload a CSV file to view the dashboard.")

