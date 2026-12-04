# ---------- Business Overview ----------

TOTAL_REVENUE_QUERY = """
    SELECT ROUND(SUM(payment_value), 2) AS total_revenue
    FROM order_payments;
"""

TOTAL_ORDERS_QUERY = """
    SELECT COUNT(DISTINCT order_id) AS total_orders
    FROM orders;
"""

TOTAL_CUSTOMERS_QUERY = """
    SELECT COUNT(DISTINCT customer_unique_id) AS total_customers
    FROM customers;
"""

TOTAL_SELLERS_QUERY = """
    SELECT COUNT(DISTINCT seller_id) as total_sellers
    FROM sellers;
"""

AVG_ORDER_VALUE_QUERY = """
    WITH order_totals AS (
        SELECT order_id, SUM(payment_value) AS order_value
        FROM order_payments
        GROUP BY order_id
    )
    SELECT ROUND(AVG(order_value), 2) AS avg_order_value
    FROM order_totals;
"""

AVG_REVIEW_SCORE_QUERY = """
    SELECT ROUND(AVG(review_score), 2) AS avg_review_score
    FROM order_reviews;
"""

# ---------- Sales Analysis ----------

MONTHLY_REVENUE_QUERY = """
    WITH monthly AS (
        SELECT
            DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS order_month,
            COUNT(DISTINCT o.order_id)                       AS orders,
            ROUND(SUM(p.payment_value), 2)                   AS revenue
        FROM orders o
        JOIN order_payments p ON o.order_id = p.order_id
        WHERE o.order_status NOT IN ('canceled', 'unavailable')
        GROUP BY order_month
    )
    SELECT
        order_month,
        orders,
        revenue,
        LAG(revenue) OVER (ORDER BY order_month) AS prev_month_revenue,
        ROUND(
            (revenue - LAG(revenue) OVER (ORDER BY order_month))
            / LAG(revenue) OVER (ORDER BY order_month) * 100, 2
        ) AS mom_growth_pct
    FROM monthly
    ORDER BY order_month;
"""

REVENUE_BY_CATEGORY_QUERY = """
    SELECT
        COALESCE(t.product_category_name_english,
                 p.product_category_name, 'unknown') AS category,
        COUNT(*)                                     AS items_sold,
        ROUND(SUM(oi.price), 2)                      AS revenue,
        ROUND(SUM(oi.price) * 100 / SUM(SUM(oi.price)) OVER (), 2) AS revenue_share_pct
    FROM order_items oi
    JOIN orders   o ON oi.order_id   = o.order_id
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN product_category_translation t
           ON p.product_category_name = t.product_category_name
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY category
    ORDER BY revenue DESC
    LIMIT 15;
"""

TOP_PRODUCTS_QUERY = """
    SELECT
        oi.product_id,
        COALESCE(t.product_category_name_english,
                 p.product_category_name, 'unknown') AS category,
        COUNT(*)                AS units_sold,
        ROUND(SUM(oi.price), 2) AS revenue,
        ROUND(AVG(oi.price), 2) AS avg_price
    FROM order_items oi
    JOIN orders   o ON oi.order_id   = o.order_id
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN product_category_translation t
           ON p.product_category_name = t.product_category_name
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY oi.product_id, category
    HAVING units_sold >= 5
    ORDER BY units_sold DESC
    LIMIT 10;
"""

SALES_BY_STATE_QUERY = """
    SELECT
        c.customer_state                AS state,
        COUNT(DISTINCT o.order_id)      AS orders,
        ROUND(SUM(p.payment_value), 2)  AS revenue,
        ROUND(SUM(p.payment_value) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value,
        ROUND(SUM(p.payment_value) * 100 / SUM(SUM(p.payment_value)) OVER (), 2) AS revenue_share_pct
    FROM orders o
    JOIN customers      c ON o.customer_id = c.customer_id
    JOIN order_payments p ON o.order_id    = p.order_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY c.customer_state
    ORDER BY revenue DESC;
"""
# ---------- Customer Analysis ----------

CUSTOMERS_BY_STATE_QUERY = """
    SELECT
        customer_state                       AS state,
        COUNT(DISTINCT customer_unique_id)   AS customers,
        ROUND(COUNT(DISTINCT customer_unique_id) * 100
              / SUM(COUNT(DISTINCT customer_unique_id)) OVER (), 2) AS customer_share_pct
    FROM customers
    GROUP BY customer_state
    ORDER BY customers DESC;
"""

CUSTOMERS_BY_CITY_QUERY = """
    SELECT
        customer_city                        AS city,
        customer_state                       AS state,
        COUNT(DISTINCT customer_unique_id)   AS customers
    FROM customers
    GROUP BY customer_city, customer_state
    ORDER BY customers DESC
    LIMIT 10;
"""

CUSTOMER_SPENDING_QUERY = """
    WITH customer_spend AS (
        SELECT
            c.customer_unique_id,
            SUM(p.payment_value) AS total_spent
        FROM orders o
        JOIN customers      c ON o.customer_id = c.customer_id
        JOIN order_payments p ON o.order_id    = p.order_id
        WHERE o.order_status NOT IN ('canceled', 'unavailable')
        GROUP BY c.customer_unique_id
    )
    SELECT
        CASE
            WHEN total_spent < 50   THEN '1. Below 50'
            WHEN total_spent < 100  THEN '2. 50 - 100'
            WHEN total_spent < 200  THEN '3. 100 - 200'
            WHEN total_spent < 500  THEN '4. 200 - 500'
            WHEN total_spent < 1000 THEN '5. 500 - 1,000'
            ELSE                         '6. 1,000 and above'
        END                              AS spending_band,
        COUNT(*)                         AS customers,
        ROUND(SUM(total_spent), 2)       AS revenue,
        ROUND(COUNT(*) * 100 / SUM(COUNT(*)) OVER (), 2)                 AS customer_share_pct,
        ROUND(SUM(total_spent) * 100 / SUM(SUM(total_spent)) OVER (), 2) AS revenue_share_pct
    FROM customer_spend
    GROUP BY spending_band
    ORDER BY spending_band;
"""

CUSTOMER_SPENDING_SUMMARY_QUERY = """
    WITH customer_spend AS (
        SELECT
            c.customer_unique_id,
            SUM(p.payment_value) AS total_spent
        FROM orders o
        JOIN customers      c ON o.customer_id = c.customer_id
        JOIN order_payments p ON o.order_id    = p.order_id
        WHERE o.order_status NOT IN ('canceled', 'unavailable')
        GROUP BY c.customer_unique_id
    )
    SELECT
        ROUND(AVG(total_spent), 2) AS avg_spend_per_customer,
        ROUND(MAX(total_spent), 2) AS max_spend,
        SUM(total_spent > (SELECT AVG(total_spent) FROM customer_spend)) AS customers_above_avg
    FROM customer_spend;
"""

REPEAT_CUSTOMERS_QUERY = """
    WITH customer_orders AS (
        SELECT
            c.customer_unique_id,
            COUNT(DISTINCT o.order_id) AS orders,
            SUM(p.payment_value)       AS total_spent
        FROM orders o
        JOIN customers      c ON o.customer_id = c.customer_id
        JOIN order_payments p ON o.order_id    = p.order_id
        WHERE o.order_status NOT IN ('canceled', 'unavailable')
        GROUP BY c.customer_unique_id
    )
    SELECT
        CASE WHEN orders > 1 THEN 'Repeat' ELSE 'New (one order)' END AS customer_type,
        COUNT(*)                          AS customers,
        SUM(orders)                       AS orders,
        ROUND(SUM(total_spent), 2)        AS revenue,
        ROUND(AVG(total_spent), 2)        AS avg_spend_per_customer,
        ROUND(COUNT(*) * 100 / SUM(COUNT(*)) OVER (), 2) AS customer_share_pct
    FROM customer_orders
    GROUP BY customer_type
    ORDER BY customers DESC;
"""

TOP_CUSTOMERS_QUERY = """
    WITH customer_spend AS (
        SELECT
            c.customer_unique_id,
            c.customer_state             AS state,
            COUNT(DISTINCT o.order_id)   AS orders,
            ROUND(SUM(p.payment_value), 2) AS total_spent
        FROM orders o
        JOIN customers      c ON o.customer_id = c.customer_id
        JOIN order_payments p ON o.order_id    = p.order_id
        WHERE o.order_status NOT IN ('canceled', 'unavailable')
        GROUP BY c.customer_unique_id, c.customer_state
    )
    SELECT *
    FROM (
        SELECT
            RANK() OVER (ORDER BY total_spent DESC) AS spend_rank,
            customer_unique_id,
            state,
            orders,
            total_spent
        FROM customer_spend
    ) ranked
    WHERE spend_rank <= 10
    ORDER BY spend_rank;
"""

# ---------- Seller & Product Analysis ----------

TOP_SELLERS_QUERY = """
    WITH seller_sales AS (
        SELECT
            oi.seller_id,
            COUNT(DISTINCT oi.order_id) AS orders,
            COUNT(*)                    AS items_sold,
            ROUND(SUM(oi.price), 2)     AS revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_status NOT IN ('canceled', 'unavailable')
        GROUP BY oi.seller_id
    )
    SELECT
        DENSE_RANK() OVER (ORDER BY ss.revenue DESC) AS revenue_rank,
        ss.seller_id,
        s.seller_city   AS city,
        s.seller_state  AS state,
        ss.orders,
        ss.items_sold,
        ss.revenue
    FROM seller_sales ss
    JOIN sellers s ON ss.seller_id = s.seller_id
    ORDER BY ss.revenue DESC
    LIMIT 10;
"""

SELLER_REVENUE_DECILE_QUERY = """
    WITH seller_sales AS (
        SELECT
            oi.seller_id,
            SUM(oi.price) AS revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_status NOT IN ('canceled', 'unavailable')
        GROUP BY oi.seller_id
    ),
    seller_deciles AS (
        SELECT
            seller_id,
            revenue,
            NTILE(10) OVER (ORDER BY revenue DESC) AS revenue_decile
        FROM seller_sales
    )
    SELECT
        CONCAT('Top ', revenue_decile * 10, '%') AS seller_group,
        COUNT(*)                     AS sellers,
        ROUND(SUM(revenue), 2)       AS revenue,
        ROUND(SUM(revenue) * 100 / SUM(SUM(revenue)) OVER (), 2) AS revenue_share_pct,
        ROUND(SUM(SUM(revenue)) OVER (ORDER BY revenue_decile) * 100
              / SUM(SUM(revenue)) OVER (), 2) AS cumulative_share_pct
    FROM seller_deciles
    GROUP BY revenue_decile
    ORDER BY revenue_decile;
"""

SELLER_REVENUE_BY_STATE_QUERY = """
    SELECT
        s.seller_state                  AS state,
        COUNT(DISTINCT s.seller_id)     AS sellers,
        ROUND(SUM(oi.price), 2)         AS revenue,
        ROUND(SUM(oi.price) / COUNT(DISTINCT s.seller_id), 2) AS revenue_per_seller
    FROM order_items oi
    JOIN orders  o ON oi.order_id  = o.order_id
    JOIN sellers s ON oi.seller_id = s.seller_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY s.seller_state
    ORDER BY revenue DESC;
"""

CATEGORY_PERFORMANCE_QUERY = """
    WITH order_review AS (
        SELECT order_id, AVG(review_score) AS review_score
        FROM order_reviews
        GROUP BY order_id
    )
    SELECT
        COALESCE(t.product_category_name_english,
                 p.product_category_name, 'unknown') AS category,
        COUNT(DISTINCT oi.order_id)          AS orders,
        COUNT(*)                             AS items_sold,
        ROUND(SUM(oi.price), 2)              AS revenue,
        ROUND(AVG(oi.price), 2)              AS avg_price,
        ROUND(AVG(oi.freight_value), 2)      AS avg_freight,
        ROUND(AVG(r.review_score), 2)        AS avg_review_score
    FROM order_items oi
    JOIN orders   o ON oi.order_id   = o.order_id
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN product_category_translation t
           ON p.product_category_name = t.product_category_name
    LEFT JOIN order_review r ON oi.order_id = r.order_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY category
    HAVING items_sold >= 100
    ORDER BY revenue DESC;
"""

SELLER_RATINGS_QUERY = """
    WITH seller_reviews AS (
        SELECT
            oi.seller_id,
            COUNT(DISTINCT r.order_id)   AS reviewed_orders,
            AVG(r.review_score)          AS avg_review_score
        FROM (SELECT DISTINCT order_id, seller_id FROM order_items) oi
        JOIN order_reviews r ON oi.order_id = r.order_id
        GROUP BY oi.seller_id
        HAVING reviewed_orders >= 20
    )
    SELECT
        CASE
            WHEN avg_review_score < 3   THEN '1. Below 3.0'
            WHEN avg_review_score < 3.5 THEN '2. 3.0 - 3.5'
            WHEN avg_review_score < 4   THEN '3. 3.5 - 4.0'
            WHEN avg_review_score < 4.5 THEN '4. 4.0 - 4.5'
            ELSE                             '5. 4.5 - 5.0'
        END                AS rating_band,
        COUNT(*)           AS sellers,
        ROUND(COUNT(*) * 100 / SUM(COUNT(*)) OVER (), 2) AS seller_share_pct
    FROM seller_reviews
    GROUP BY rating_band
    ORDER BY rating_band;
"""

LOWEST_RATED_SELLERS_QUERY = """
    WITH seller_reviews AS (
        SELECT
            oi.seller_id,
            COUNT(DISTINCT r.order_id)       AS reviewed_orders,
            ROUND(AVG(r.review_score), 2)    AS avg_review_score
        FROM (SELECT DISTINCT order_id, seller_id FROM order_items) oi
        JOIN order_reviews r ON oi.order_id = r.order_id
        GROUP BY oi.seller_id
        HAVING reviewed_orders >= 20
    )
    SELECT
        sr.seller_id,
        s.seller_state AS state,
        sr.reviewed_orders,
        sr.avg_review_score
    FROM seller_reviews sr
    JOIN sellers s ON sr.seller_id = s.seller_id
    WHERE sr.avg_review_score < (SELECT AVG(avg_review_score) FROM seller_reviews)
    ORDER BY sr.avg_review_score ASC, sr.reviewed_orders DESC
    LIMIT 10;
"""

# ---------- Delivery Analysis ----------

DELIVERY_KPI_QUERY = """
    SELECT
        COUNT(*) AS delivered_orders,
        ROUND(AVG(DATEDIFF(order_delivered_customer_date, order_purchase_timestamp)), 2)
            AS avg_delivery_days,
        ROUND(AVG(DATEDIFF(order_estimated_delivery_date, order_purchase_timestamp)), 2)
            AS avg_estimated_days,
        ROUND(AVG(DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)) * 100, 2)
            AS delayed_pct
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL;
"""

ON_TIME_VS_DELAYED_QUERY = """
    SELECT
        CASE
            WHEN DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)
            THEN 'Delayed' ELSE 'On-Time'
        END                AS delivery_status,
        COUNT(*)           AS orders,
        ROUND(COUNT(*) * 100 / SUM(COUNT(*)) OVER (), 2) AS order_share_pct,
        ROUND(AVG(DATEDIFF(order_delivered_customer_date, order_purchase_timestamp)), 2)
            AS avg_delivery_days
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
    GROUP BY delivery_status;
"""

MONTHLY_DELAY_QUERY = """
    SELECT
        DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS order_month,
        COUNT(*) AS delivered_orders,
        ROUND(AVG(DATEDIFF(order_delivered_customer_date, order_purchase_timestamp)), 2)
            AS avg_delivery_days,
        ROUND(AVG(DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)) * 100, 2)
            AS delayed_pct
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
    GROUP BY order_month
    ORDER BY order_month;
"""

DELIVERY_BY_STATE_QUERY = """
    SELECT
        c.customer_state AS state,
        COUNT(*)         AS delivered_orders,
        ROUND(AVG(DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp)), 2)
            AS avg_delivery_days,
        ROUND(AVG(DATE(o.order_delivered_customer_date) > DATE(o.order_estimated_delivery_date)) * 100, 2)
            AS delayed_pct
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
    GROUP BY c.customer_state
    ORDER BY avg_delivery_days DESC;
"""

DELAY_VS_REVIEW_QUERY = """
    WITH order_delay AS (
        SELECT
            o.order_id,
            DATEDIFF(DATE(o.order_delivered_customer_date), DATE(o.order_estimated_delivery_date))
                AS delay_days,
            r.review_score
        FROM orders o
        JOIN (
            SELECT order_id, AVG(review_score) AS review_score
            FROM order_reviews
            GROUP BY order_id
        ) r ON o.order_id = r.order_id
        WHERE o.order_status = 'delivered'
          AND o.order_delivered_customer_date IS NOT NULL
    )
    SELECT
        CASE
            WHEN delay_days <= -15 THEN '1. 15+ days early'
            WHEN delay_days <= -8  THEN '2. 8-14 days early'
            WHEN delay_days <= 0   THEN '3. On time to 7 days early'
            WHEN delay_days <= 3   THEN '4. 1-3 days late'
            WHEN delay_days <= 7   THEN '5. 4-7 days late'
            WHEN delay_days <= 14  THEN '6. 8-14 days late'
            ELSE                        '7. 15+ days late'
        END                          AS delay_band,
        COUNT(*)                     AS orders,
        ROUND(AVG(review_score), 2)  AS avg_review_score,
        ROUND(AVG(review_score <= 2) * 100, 2) AS low_review_pct
    FROM order_delay
    GROUP BY delay_band
    ORDER BY delay_band;
"""

# ---------- Customer Experience ----------

REVIEW_DISTRIBUTION_QUERY = """
    SELECT
        review_score,
        COUNT(*) AS reviews,
        ROUND(COUNT(*) * 100 / SUM(COUNT(*)) OVER (), 2) AS review_share_pct
    FROM order_reviews
    GROUP BY review_score
    ORDER BY review_score;
"""

REVIEWS_BY_CATEGORY_QUERY = """
    WITH order_category AS (
        SELECT DISTINCT
            oi.order_id,
            COALESCE(t.product_category_name_english,
                     p.product_category_name, 'unknown') AS category
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        LEFT JOIN product_category_translation t
               ON p.product_category_name = t.product_category_name
    )
    SELECT
        oc.category,
        COUNT(*)                           AS reviews,
        ROUND(AVG(r.review_score), 2)      AS avg_review_score,
        ROUND(AVG(r.review_score = 5) * 100, 2) AS five_star_pct,
        ROUND(AVG(r.review_score <= 2) * 100, 2) AS low_review_pct
    FROM order_category oc
    JOIN order_reviews r ON oc.order_id = r.order_id
    GROUP BY oc.category
    HAVING reviews >= 100
    ORDER BY avg_review_score DESC;
"""

RATING_VS_DELIVERY_QUERY = """
    WITH order_review AS (
        SELECT order_id, ROUND(AVG(review_score)) AS review_score
        FROM order_reviews
        GROUP BY order_id
    )
    SELECT
        r.review_score,
        COUNT(*) AS orders,
        ROUND(AVG(DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp)), 2)
            AS avg_delivery_days,
        ROUND(AVG(DATE(o.order_delivered_customer_date) > DATE(o.order_estimated_delivery_date)) * 100, 2)
            AS delayed_pct
    FROM orders o
    JOIN order_review r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
    GROUP BY r.review_score
    ORDER BY r.review_score;
"""
