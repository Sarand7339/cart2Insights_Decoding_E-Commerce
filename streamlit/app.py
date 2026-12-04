import streamlit as st
from database import fetch_data
from queries import (
    TOTAL_REVENUE_QUERY, TOTAL_ORDERS_QUERY, TOTAL_CUSTOMERS_QUERY,
    TOTAL_SELLERS_QUERY, AVG_ORDER_VALUE_QUERY, AVG_REVIEW_SCORE_QUERY,
    MONTHLY_REVENUE_QUERY, REVENUE_BY_CATEGORY_QUERY, TOP_PRODUCTS_QUERY,
    SALES_BY_STATE_QUERY,
    CUSTOMERS_BY_STATE_QUERY, CUSTOMERS_BY_CITY_QUERY, CUSTOMER_SPENDING_QUERY,
    CUSTOMER_SPENDING_SUMMARY_QUERY, REPEAT_CUSTOMERS_QUERY, TOP_CUSTOMERS_QUERY,
    TOP_SELLERS_QUERY, SELLER_REVENUE_DECILE_QUERY, SELLER_REVENUE_BY_STATE_QUERY,
    CATEGORY_PERFORMANCE_QUERY, SELLER_RATINGS_QUERY, LOWEST_RATED_SELLERS_QUERY,
    DELIVERY_KPI_QUERY, ON_TIME_VS_DELAYED_QUERY, MONTHLY_DELAY_QUERY,
    DELIVERY_BY_STATE_QUERY, DELAY_VS_REVIEW_QUERY,
    REVIEW_DISTRIBUTION_QUERY, REVIEWS_BY_CATEGORY_QUERY, RATING_VS_DELIVERY_QUERY
)
from utils import format_currency, format_number, format_score

st.set_page_config(page_title="Cart2Insights - E-Commerce Analytics", page_icon="🛒", layout="wide")

# ---------- Page style ----------

st.markdown(
    """
    <style>
    /* Right side: use the full page width */
    [data-testid="stMainBlockContainer"] {
        max-width: 100%;
        padding-top: 2rem;
        padding-left: 3rem;
        padding-right: 3rem;
    }

    /* Sidebar: wider, with large tab-style buttons */
    [data-testid="stSidebar"] {
        min-width: 320px;
        max-width: 320px;
    }
    [data-testid="stSidebar"] h1 {
        font-size: 1.8rem;
    }
    [data-testid="stSidebar"] .stButton button {
        justify-content: flex-start;
        padding: 0.9rem 1.2rem;
        border-radius: 10px;
        margin-bottom: 0.15rem;
    }
    [data-testid="stSidebar"] .stButton button p {
        font-size: 1.1rem;
        font-weight: 600;
    }

    /* KPI cards: bordered boxes with bigger numbers */
    [data-testid="stMetric"] {
        border: 1px solid rgba(128, 128, 128, 0.35);
        border-radius: 12px;
        padding: 1rem 1.3rem;
    }
    [data-testid="stMetricValue"] {
        font-size: 2.2rem;
    }
    [data-testid="stMetricLabel"] p {
        font-size: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------- Sidebar menu ----------

pages = [
    "Business Overview",
    "Sales Analysis",
    "Customer Analysis",
    "Seller & Product Analysis",
    "Delivery Analysis",
    "Customer Experience",
]

if "page" not in st.session_state:
    st.session_state.page = pages[0]


# Remember which section was clicked
def select_page(name):
    st.session_state.page = name


st.sidebar.title("Cart2Insights")
st.sidebar.caption("E-Commerce Analytics Dashboard")
st.sidebar.divider()

for name in pages:
    st.sidebar.button(
        name,
        key=f"nav_{name}",
        on_click=select_page,
        args=(name,),
        type="primary" if st.session_state.page == name else "secondary",
        width="stretch"
    )

page = st.session_state.page

# KPI values (also used in Customer Experience)
total_revenue = fetch_data(TOTAL_REVENUE_QUERY).iloc[0, 0]
total_orders = fetch_data(TOTAL_ORDERS_QUERY).iloc[0, 0]
total_customers = fetch_data(TOTAL_CUSTOMERS_QUERY).iloc[0, 0]
total_sellers = fetch_data(TOTAL_SELLERS_QUERY).iloc[0, 0]
avg_order_value = fetch_data(AVG_ORDER_VALUE_QUERY).iloc[0, 0]
avg_review_score = fetch_data(AVG_REVIEW_SCORE_QUERY).iloc[0, 0]

# ---------- 1. Business Overview ----------

if page == "Business Overview":
    st.title("Business Overview")

    row1 = st.columns(3)
    row1[0].metric("Total Revenue", format_currency(total_revenue))
    row1[1].metric("Total Orders", format_number(total_orders))
    row1[2].metric("Total Customers", format_number(total_customers))

    row2 = st.columns(3)
    row2[0].metric("Total Sellers", format_number(total_sellers))
    row2[1].metric("Average Order Value", format_currency(avg_order_value))
    row2[2].metric("Average Review Score", format_score(avg_review_score))

    st.divider()

    overview_monthly_df = fetch_data(MONTHLY_REVENUE_QUERY)
    overview_monthly_df = overview_monthly_df[
        (overview_monthly_df["order_month"] >= "2017-01") & (overview_monthly_df["order_month"] <= "2018-08")
    ]

    st.subheader("Monthly revenue (2017-01 to 2018-08)")
    st.area_chart(overview_monthly_df.set_index("order_month")["revenue"], height=320)

    col1, col2 = st.columns(2)

    col1.subheader("Top 10 categories by revenue")
    col1.bar_chart(
        fetch_data(REVENUE_BY_CATEGORY_QUERY).head(10).set_index("category")["revenue"],
        horizontal=True, sort="-revenue", height=380
    )

    col2.subheader("Review score distribution")
    col2.bar_chart(
        fetch_data(REVIEW_DISTRIBUTION_QUERY).set_index("review_score")["reviews"],
        height=380
    )

# ---------- 2. Sales Analysis ----------

if page == "Sales Analysis":
    st.title("Sales Analysis")
    st.caption("Excludes canceled and unavailable orders, so totals are slightly below the Business Overview card.")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Monthly Revenue", "Revenue by Category", "Top Products", "Sales by Location"]
    )

    with tab1:
        monthly_df = fetch_data(MONTHLY_REVENUE_QUERY)

        trim = st.checkbox("Hide incomplete months (before 2017-01 and after 2018-08)", value=True)
        if trim:
            monthly_df = monthly_df[
                (monthly_df["order_month"] >= "2017-01") & (monthly_df["order_month"] <= "2018-08")
            ]

        st.line_chart(monthly_df.set_index("order_month")["revenue"])

    with tab2:
        category_df = fetch_data(REVENUE_BY_CATEGORY_QUERY)
        st.bar_chart(category_df.set_index("category")["revenue"], sort="-revenue")

    with tab3:
        products_df = fetch_data(TOP_PRODUCTS_QUERY)
        st.subheader("Top 10 products by units sold")
        st.bar_chart(products_df.set_index("product_id")["units_sold"], horizontal=True, sort="-units_sold")

    with tab4:
        state_df = fetch_data(SALES_BY_STATE_QUERY)
        st.bar_chart(state_df.set_index("state")["revenue"], sort="-revenue")

# ---------- 3. Customer Analysis ----------

if page == "Customer Analysis":
    st.title("Customer Analysis")
    st.caption("Customers are counted by customer_unique_id (one person can have several customer_id values). Spending excludes canceled and unavailable orders.")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Customer Distribution", "Customer Spending", "Repeat vs New", "Top Customers"]
    )

    with tab1:
        customers_state_df = fetch_data(CUSTOMERS_BY_STATE_QUERY)
        customers_city_df = fetch_data(CUSTOMERS_BY_CITY_QUERY)

        st.subheader("Customers by state")
        st.bar_chart(customers_state_df.set_index("state")["customers"], sort="-customers")

        st.subheader("Top 10 cities by customers")
        st.bar_chart(customers_city_df.set_index("city")["customers"], horizontal=True, sort="-customers")

    with tab2:
        spending_df = fetch_data(CUSTOMER_SPENDING_QUERY)
        spending_summary_df = fetch_data(CUSTOMER_SPENDING_SUMMARY_QUERY)

        row = st.columns(3)
        row[0].metric("Average spend per customer", format_currency(spending_summary_df.iloc[0]["avg_spend_per_customer"]))
        row[1].metric("Highest customer spend", format_currency(spending_summary_df.iloc[0]["max_spend"]))
        row[2].metric("Customers above average spend", format_number(spending_summary_df.iloc[0]["customers_above_avg"]))

        st.subheader("Customers and revenue share by spending band (%)")
        st.bar_chart(
            spending_df.set_index("spending_band")[["customer_share_pct", "revenue_share_pct"]],
            stack=False
        )

    with tab3:
        repeat_df = fetch_data(REPEAT_CUSTOMERS_QUERY)

        repeat_row = repeat_df[repeat_df["customer_type"] == "Repeat"].iloc[0]
        new_row = repeat_df[repeat_df["customer_type"] != "Repeat"].iloc[0]

        row = st.columns(3)
        row[0].metric("Repeat customers", format_number(repeat_row["customers"]), f"{repeat_row['customer_share_pct']:.2f}% of customers")
        row[1].metric("Avg spend – repeat", format_currency(repeat_row["avg_spend_per_customer"]))
        row[2].metric("Avg spend – new (one order)", format_currency(new_row["avg_spend_per_customer"]))

        st.bar_chart(repeat_df.set_index("customer_type")["customers"])

    with tab4:
        top_customers_df = fetch_data(TOP_CUSTOMERS_QUERY)
        st.subheader("Top 10 customers by total spend")
        st.bar_chart(top_customers_df.set_index("customer_unique_id")["total_spent"], horizontal=True, sort="-total_spent")

# ---------- 4. Seller & Product Analysis ----------

if page == "Seller & Product Analysis":
    st.title("Seller & Product Analysis")
    st.caption("Seller and category revenue = item price (without freight), excluding canceled and unavailable orders.")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Top Sellers", "Seller Revenue", "Category Performance", "Seller Ratings"]
    )

    with tab1:
        top_sellers_df = fetch_data(TOP_SELLERS_QUERY)
        st.subheader("Top 10 sellers by revenue")
        st.bar_chart(top_sellers_df.set_index("seller_id")["revenue"], horizontal=True, sort="-revenue")

    with tab2:
        decile_df = fetch_data(SELLER_REVENUE_DECILE_QUERY)
        seller_state_df = fetch_data(SELLER_REVENUE_BY_STATE_QUERY)

        top_10_share = decile_df.iloc[0]["revenue_share_pct"]
        st.metric("Revenue share of the top 10% of sellers", f"{top_10_share:.2f}%")

        st.subheader("Revenue concentration – sellers split into 10 equal groups")
        st.bar_chart(decile_df.set_index("seller_group")["revenue_share_pct"], sort=False)

        st.subheader("Seller revenue by state")
        st.bar_chart(seller_state_df.set_index("state")["revenue"], sort="-revenue")

    with tab3:
        category_perf_df = fetch_data(CATEGORY_PERFORMANCE_QUERY)

        metric = st.selectbox(
            "Compare categories by",
            ["revenue", "orders", "items_sold", "avg_price", "avg_freight", "avg_review_score"]
        )
        top_n = st.slider("Number of categories", 5, len(category_perf_df), 15)

        chart_df = category_perf_df.sort_values(metric, ascending=False).head(top_n)
        st.bar_chart(chart_df.set_index("category")[metric], horizontal=True, sort="-" + metric)
        st.caption("Categories with at least 100 items sold.")

    with tab4:
        seller_ratings_df = fetch_data(SELLER_RATINGS_QUERY)
        lowest_sellers_df = fetch_data(LOWEST_RATED_SELLERS_QUERY)

        st.subheader("Sellers by average review score (sellers with 20+ reviewed orders)")
        st.bar_chart(seller_ratings_df.set_index("rating_band")["sellers"])

        st.subheader("10 lowest-rated sellers (below the average seller rating)")
        st.bar_chart(lowest_sellers_df.set_index("seller_id")["avg_review_score"], horizontal=True, sort="avg_review_score")

# ---------- 5. Delivery Analysis ----------

if page == "Delivery Analysis":
    st.title("Delivery Analysis")
    st.caption("Delivered orders only. Delayed = delivered after the estimated delivery date.")

    delivery_kpi_df = fetch_data(DELIVERY_KPI_QUERY)

    row = st.columns(4)
    row[0].metric("Delivered orders", format_number(delivery_kpi_df.iloc[0]["delivered_orders"]))
    row[1].metric("Avg delivery time", f"{delivery_kpi_df.iloc[0]['avg_delivery_days']:.1f} days")
    row[2].metric("Avg estimated time", f"{delivery_kpi_df.iloc[0]['avg_estimated_days']:.1f} days")
    row[3].metric("Delayed orders", f"{delivery_kpi_df.iloc[0]['delayed_pct']:.2f}%")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["On-Time vs Delayed", "Delivery Trend", "Delivery by Location", "Delay vs Review Score"]
    )

    with tab1:
        on_time_df = fetch_data(ON_TIME_VS_DELAYED_QUERY)
        st.bar_chart(on_time_df.set_index("delivery_status")["orders"])

    with tab2:
        monthly_delay_df = fetch_data(MONTHLY_DELAY_QUERY)
        monthly_delay_df = monthly_delay_df[
            (monthly_delay_df["order_month"] >= "2017-01") & (monthly_delay_df["order_month"] <= "2018-08")
        ]

        st.subheader("Average delivery days and % delayed by purchase month (2017-01 to 2018-08)")
        st.line_chart(monthly_delay_df.set_index("order_month")[["avg_delivery_days", "delayed_pct"]])

    with tab3:
        delivery_state_df = fetch_data(DELIVERY_BY_STATE_QUERY)

        measure = st.radio("Show", ["avg_delivery_days", "delayed_pct"], horizontal=True)
        st.bar_chart(delivery_state_df.set_index("state")[measure], sort="-" + measure)

    with tab4:
        delay_review_df = fetch_data(DELAY_VS_REVIEW_QUERY)

        st.subheader("Average review score by delivery delay (days vs estimated date)")
        st.bar_chart(delay_review_df.set_index("delay_band")["avg_review_score"])

        st.subheader("% of low reviews (1–2 stars) by delivery delay")
        st.bar_chart(delay_review_df.set_index("delay_band")["low_review_pct"])

# ---------- 6. Customer Experience ----------

if page == "Customer Experience":
    st.title("Customer Experience")

    tab1, tab2, tab3 = st.tabs(
        ["Review Score Distribution", "Reviews by Category", "Rating vs Delivery"]
    )

    with tab1:
        review_dist_df = fetch_data(REVIEW_DISTRIBUTION_QUERY)

        five_star = review_dist_df.loc[review_dist_df["review_score"] == 5, "review_share_pct"].iloc[0]
        low_star = review_dist_df.loc[review_dist_df["review_score"] <= 2, "review_share_pct"].sum()

        row = st.columns(3)
        row[0].metric("Average review score", format_score(avg_review_score))
        row[1].metric("5-star reviews", f"{five_star:.2f}%")
        row[2].metric("1–2 star reviews", f"{low_star:.2f}%")

        st.bar_chart(review_dist_df.set_index("review_score")["reviews"])

    with tab2:
        reviews_category_df = fetch_data(REVIEWS_BY_CATEGORY_QUERY)

        col1, col2 = st.columns(2)
        col1.subheader("Best-rated categories")
        col1.bar_chart(reviews_category_df.head(10).set_index("category")["avg_review_score"], horizontal=True, sort="-avg_review_score")
        col2.subheader("Worst-rated categories")
        col2.bar_chart(reviews_category_df.tail(10).set_index("category")["avg_review_score"], horizontal=True, sort="avg_review_score")

        st.caption("Categories with at least 100 reviews.")

    with tab3:
        rating_delivery_df = fetch_data(RATING_VS_DELIVERY_QUERY)

        col1, col2 = st.columns(2)
        col1.subheader("Avg delivery days by review score")
        col1.bar_chart(rating_delivery_df.set_index("review_score")["avg_delivery_days"])
        col2.subheader("% delayed orders by review score")
        col2.bar_chart(rating_delivery_df.set_index("review_score")["delayed_pct"])
