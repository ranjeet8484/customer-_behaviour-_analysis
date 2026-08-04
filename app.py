import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# ------------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Retail Customer Shopping Behavior Dashboard",
    page_icon="🛍️",
    layout="wide",
)

# ------------------------------------------------------------------
# DATA LOADING
# ------------------------------------------------------------------
DATA_PATH = os.path.join(os.path.dirname(__file__), "customer_shopping_behavior.csv")


@st.cache_data
def load_data(path):
    df = pd.read_csv(path)

    # Standardize column names to snake_case (mirrors the original Python cleaning step)
    df.columns = [c.strip().lower().replace(" ", "_").replace("(usd)", "").strip("_") for c in df.columns]

    # Fill missing review ratings with the median rating of the same category
    if "review_rating" in df.columns:
        df["review_rating"] = df.groupby("category")["review_rating"].transform(
            lambda x: x.fillna(x.median())
        )

    # Feature engineering: age_group
    bins = [17, 25, 40, 60, 70]
    labels = ["Young Adult (18-25)", "Adult (26-40)", "Middle-Aged (41-60)", "Senior (61-70)"]
    df["age_group"] = pd.cut(df["age"], bins=bins, labels=labels, include_lowest=True)

    # Feature engineering: customer segment (based on previous purchases)
    def segment(p):
        if p == 1:
            return "New"
        elif 2 <= p <= 10:
            return "Returning"
        else:
            return "Loyal"

    df["customer_segment"] = df["previous_purchases"].apply(segment)

    return df


if not os.path.exists(DATA_PATH):
    st.error(
        "Could not find `customer_shopping_behavior.csv` next to app.py. "
        "Make sure the CSV file is in the same folder/repo as this script."
    )
    st.stop()

df = load_data(DATA_PATH)

# ------------------------------------------------------------------
# SIDEBAR FILTERS
# ------------------------------------------------------------------
st.sidebar.header("Filters")

subscription_filter = st.sidebar.multiselect(
    "Subscription Status",
    options=sorted(df["subscription_status"].dropna().unique()),
    default=sorted(df["subscription_status"].dropna().unique()),
)

gender_filter = st.sidebar.multiselect(
    "Gender",
    options=sorted(df["gender"].dropna().unique()),
    default=sorted(df["gender"].dropna().unique()),
)

category_filter = st.sidebar.multiselect(
    "Category",
    options=sorted(df["category"].dropna().unique()),
    default=sorted(df["category"].dropna().unique()),
)

shipping_filter = st.sidebar.multiselect(
    "Shipping Type",
    options=sorted(df["shipping_type"].dropna().unique()),
    default=sorted(df["shipping_type"].dropna().unique()),
)

filtered = df[
    df["subscription_status"].isin(subscription_filter)
    & df["gender"].isin(gender_filter)
    & df["category"].isin(category_filter)
    & df["shipping_type"].isin(shipping_filter)
]

if filtered.empty:
    st.warning("No data matches the selected filters. Adjust your filters in the sidebar.")
    st.stop()

# ------------------------------------------------------------------
# HEADER + KPIs
# ------------------------------------------------------------------
st.title("🛍️ Customer Shopping Behavior Dashboard")
st.caption("Interactive Streamlit version of the Power BI dashboard")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Number of Customers", f"{filtered['customer_id'].nunique():,}")
k2.metric("Average Purchase Amount", f"${filtered['purchase_amount'].mean():.2f}")
k3.metric("Average Review Rating", f"{filtered['review_rating'].mean():.2f}")
k4.metric("Total Revenue", f"${filtered['purchase_amount'].sum():,.0f}")

st.divider()

# ------------------------------------------------------------------
# ROW 1: Subscription split | Revenue by Category | Sales by Category
# ------------------------------------------------------------------
c1, c2, c3 = st.columns([1, 1, 1])

with c1:
    st.subheader("Customers by Subscription Status")
    sub_counts = filtered["subscription_status"].value_counts().reset_index()
    sub_counts.columns = ["subscription_status", "count"]
    fig = px.pie(sub_counts, names="subscription_status", values="count", hole=0.55,
                 color_discrete_sequence=["#C2185B", "#7B1FA2"])
    fig.update_traces(textinfo="percent+label")
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Revenue by Category")
    rev_cat = filtered.groupby("category")["purchase_amount"].sum().sort_values(ascending=False).reset_index()
    fig = px.bar(rev_cat, x="category", y="purchase_amount", color_discrete_sequence=["#3949AB"])
    fig.update_layout(yaxis_title="Revenue (USD)", xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

with c3:
    st.subheader("Sales (Orders) by Category")
    sales_cat = filtered.groupby("category")["customer_id"].count().sort_values(ascending=False).reset_index()
    sales_cat.columns = ["category", "orders"]
    fig = px.bar(sales_cat, x="category", y="orders", color_discrete_sequence=["#3949AB"])
    fig.update_layout(xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------------------
# ROW 2: Revenue by Age Group | Sales by Age Group
# ------------------------------------------------------------------
c4, c5 = st.columns(2)

with c4:
    st.subheader("Revenue by Age Group")
    rev_age = filtered.groupby("age_group", observed=True)["purchase_amount"].sum().reset_index()
    fig = px.bar(rev_age, x="purchase_amount", y="age_group", orientation="h",
                 color_discrete_sequence=["#3949AB"])
    fig.update_layout(xaxis_title="Revenue (USD)", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

with c5:
    st.subheader("Sales (Orders) by Age Group")
    sales_age = filtered.groupby("age_group", observed=True)["customer_id"].count().reset_index()
    sales_age.columns = ["age_group", "orders"]
    fig = px.bar(sales_age, x="orders", y="age_group", orientation="h",
                 color_discrete_sequence=["#3949AB"])
    fig.update_layout(yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ------------------------------------------------------------------
# SQL BUSINESS QUESTIONS, REPRODUCED IN PANDAS
# ------------------------------------------------------------------
st.header("📊 Business Question Deep-Dives")

tabs = st.tabs([
    "Revenue by Gender",
    "High-Spend Discount Users",
    "Top 5 Rated Products",
    "Shipping Comparison",
    "Subscribers vs Non-Subscribers",
    "Discount-Dependent Products",
    "Customer Segmentation",
    "Top 3 per Category",
    "Repeat Buyers & Subscriptions",
])

with tabs[0]:
    st.subheader("Total Revenue: Male vs Female")
    rev_gender = filtered.groupby("gender")["purchase_amount"].sum().reset_index()
    fig = px.bar(rev_gender, x="gender", y="purchase_amount", color="gender")
    st.plotly_chart(fig, use_container_width=True)

with tabs[1]:
    st.subheader("Customers Who Used a Discount But Spent Above Average")
    avg_amt = filtered["purchase_amount"].mean()
    high_spenders = filtered[
        (filtered["discount_applied"] == "Yes") & (filtered["purchase_amount"] >= avg_amt)
    ][["customer_id", "purchase_amount"]].sort_values("purchase_amount", ascending=False)
    st.write(f"Average purchase amount: **${avg_amt:.2f}**  |  Matching customers: **{len(high_spenders)}**")
    st.dataframe(high_spenders, use_container_width=True, height=300)

with tabs[2]:
    st.subheader("Top 5 Products by Average Review Rating")
    top_rated = (
        filtered.groupby("item_purchased")["review_rating"]
        .mean().round(2).sort_values(ascending=False).head(5).reset_index()
    )
    top_rated.columns = ["Item", "Average Rating"]
    fig = px.bar(top_rated, x="Item", y="Average Rating", color_discrete_sequence=["#00897B"])
    st.plotly_chart(fig, use_container_width=True)

with tabs[3]:
    st.subheader("Average Purchase Amount: Standard vs Express Shipping")
    ship = filtered[filtered["shipping_type"].isin(["Standard", "Express"])]
    ship_avg = ship.groupby("shipping_type")["purchase_amount"].mean().round(2).reset_index()
    fig = px.bar(ship_avg, x="shipping_type", y="purchase_amount", color="shipping_type")
    st.plotly_chart(fig, use_container_width=True)

with tabs[4]:
    st.subheader("Subscribers vs Non-Subscribers")
    sub_stats = filtered.groupby("subscription_status").agg(
        revenue=("purchase_amount", "sum"),
        total_customers=("customer_id", "count"),
        avg_purchase=("purchase_amount", "mean"),
    ).round(2).reset_index()
    st.dataframe(sub_stats, use_container_width=True)

with tabs[5]:
    st.subheader("Top 5 Products by Discount Rate")
    disc = filtered.groupby("item_purchased").apply(
        lambda g: round(100 * (g["discount_applied"] == "Yes").sum() / len(g), 2)
    ).sort_values(ascending=False).head(5).reset_index()
    disc.columns = ["Item", "Discount Rate (%)"]
    fig = px.bar(disc, x="Item", y="Discount Rate (%)", color_discrete_sequence=["#F4511E"])
    st.plotly_chart(fig, use_container_width=True)

with tabs[6]:
    st.subheader("Customer Segments: New / Returning / Loyal")
    seg_counts = filtered["customer_segment"].value_counts().reset_index()
    seg_counts.columns = ["Segment", "Number of Customers"]
    fig = px.bar(seg_counts, x="Segment", y="Number of Customers", color="Segment")
    st.plotly_chart(fig, use_container_width=True)

with tabs[7]:
    st.subheader("Top 3 Most Purchased Products per Category")
    counts = (
        filtered.groupby(["category", "item_purchased"])["customer_id"]
        .count().reset_index(name="total_orders")
    )
    counts["item_rank"] = counts.groupby("category")["total_orders"].rank(method="first", ascending=False)
    top3 = counts[counts["item_rank"] <= 3].sort_values(["category", "item_rank"])
    st.dataframe(top3[["category", "item_rank", "item_purchased", "total_orders"]], use_container_width=True, height=350)

with tabs[8]:
    st.subheader("Repeat Buyers (>5 Previous Purchases) — Subscription Status")
    repeat = filtered[filtered["previous_purchases"] > 5]
    repeat_counts = repeat["subscription_status"].value_counts().reset_index()
    repeat_counts.columns = ["Subscription Status", "Repeat Buyers"]
    fig = px.bar(repeat_counts, x="Subscription Status", y="Repeat Buyers", color="Subscription Status")
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.caption(
    f"Developed by Ranjeet Paswan | Python • Streamlit • Plotly • SQL | Last Updated: {datetime.now().strftime('%d %b %Y')}"
)
