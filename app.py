import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------
# PAGE CONFIG (MUST BE FIRST STREAMLIT COMMAND)
# ---------------------------------------------------
st.set_page_config(
    page_title="Nassau Candy Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------
st.markdown("""
<style>
.main {
    background-color: white;
}
section[data-testid="stSidebar"] {
    background-color: #F7F7F7;
}
h1, h2, h3, h4 {
    color: black;
}
div[data-testid="metric-container"] {
    background-color: #F5F5F5;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #E5E5E5;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------
df = pd.read_csv("data/cleaned_data.csv")

# Date column
df["Order Date"] = pd.to_datetime(
    df["Order Date"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

# Margin %
df["Gross Margin %"] = (
    df["Gross Profit"] / df["Sales"].replace(0, 1)
) * 100

# Remove bad dates
df = df.dropna(subset=["Order Date"])

# ---------------------------------------------------
# TITLE
# ---------------------------------------------------
st.markdown("""
<h1 style='color:black;'>📊 Nassau Candy Profitability Dashboard</h1>
<h4 style='color:gray;'>Business Intelligence Overview</h4>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------
st.sidebar.title("🔍 Filters")

# Date Filter
start_date, end_date = st.sidebar.date_input(
    "📅 Select Date Range",
    [df["Order Date"].min(), df["Order Date"].max()]
)

# Apply Date Filter
df = df[
    (df["Order Date"] >= pd.to_datetime(start_date)) &
    (df["Order Date"] <= pd.to_datetime(end_date))
]

# Division Filter
division = st.sidebar.multiselect(
    "🏷 Select Division",
    options=df["Division"].unique(),
    default=df["Division"].unique()
)

df = df[df["Division"].isin(division)]

# Product Search
product_search = st.sidebar.text_input("🔎 Search Product")

if product_search:
    df = df[
        df["Product Name"].str.contains(
            product_search,
            case=False,
            na=False
        )
    ]

# Margin Filter
margin_filter = st.sidebar.slider(
    "📈 Minimum Margin %",
    0, 100, 0
)

df = df[df["Gross Margin %"] >= margin_filter]

# ---------------------------------------------------
# KPI SECTION
# ---------------------------------------------------
st.markdown("## 📌 Key Metrics")

col1, col2, col3 = st.columns(3)

col1.metric(
    "💰 Total Sales",
    f"${df['Sales'].sum():,.0f}"
)

col2.metric(
    "📈 Total Profit",
    f"${df['Gross Profit'].sum():,.0f}"
)

col3.metric(
    "📊 Avg Margin %",
    f"{df['Gross Margin %'].mean():.2f}%"
)

st.markdown("---")

# ---------------------------------------------------
# CHART 1 - TOP PRODUCTS
# ---------------------------------------------------
top_products = (
    df.groupby("Product Name")["Gross Profit"]
    .sum()
    .reset_index()
    .sort_values(by="Gross Profit", ascending=False)
    .head(10)
)

fig1 = px.bar(
    top_products,
    x="Gross Profit",
    y="Product Name",
    orientation="h",
    color="Gross Profit",
    title="Top 10 Products by Profit",
    text_auto=True
)

fig1.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="black")
)

# ---------------------------------------------------
# CHART 2 - COST VS PROFIT
# ---------------------------------------------------
fig2 = px.scatter(
    df,
    x="Cost",
    y="Gross Profit",
    color="Division",
    size="Sales",
    hover_name="Product Name",
    title="Cost vs Profit Analysis"
)

fig2.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="black")
)

# ---------------------------------------------------
# CHART 3 - DIVISION PERFORMANCE
# ---------------------------------------------------
division_df = (
    df.groupby("Division")[["Sales", "Gross Profit"]]
    .sum()
    .reset_index()
)

fig3 = px.bar(
    division_df,
    x="Division",
    y=["Sales", "Gross Profit"],
    barmode="group",
    title="Division Performance"
)

fig3.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="black")
)

# ---------------------------------------------------
# CHART 4 - PARETO ANALYSIS
# ---------------------------------------------------
pareto = (
    df.groupby("Product Name")["Gross Profit"]
    .sum()
    .reset_index()
    .sort_values(by="Gross Profit", ascending=False)
)

pareto["Cumulative %"] = (
    pareto["Gross Profit"].cumsum() /
    pareto["Gross Profit"].sum()
) * 100

fig4 = px.line(
    pareto,
    x=pareto.index,
    y="Cumulative %",
    title="Pareto Analysis (80/20 Rule)"
)

fig4.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="black")
)

# ---------------------------------------------------
# DISPLAY CHARTS
# ---------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")

st.plotly_chart(fig4, use_container_width=True)

# ---------------------------------------------------
# FOOTER
# ---------------------------------------------------
st.markdown("---")
st.markdown(
    "<center>📌 Developed by You | Nassau Candy Analysis Project</center>",
    unsafe_allow_html=True
)