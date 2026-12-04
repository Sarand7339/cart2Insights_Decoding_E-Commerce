# cart2Insights_Decoding_E-Commerce
An end-to-end e-commerce data analytics project using Python, Pandas, MySQL, SQL, and Streamlit to analyze sales performance, customer behavior, product trends, seller performance, delivery operations, and customer satisfaction through interactive dashboards.

# Cart2Insights: Decoding E-Commerce Performance

An end-to-end data analytics project on the Olist Brazilian e-commerce dataset. It covers about 100,000 orders from 2016 to 2018.

The raw CSV files are cleaned with Pandas, stored in MySQL, analysed with SQL, EDA and statistical tests, and then presented in an interactive Streamlit dashboard.

## Objective

An e-commerce platform has data spread across many related tables: orders, customers, products, sellers, payments, deliveries and reviews. The goal of this project is to turn that raw data into clear business insights about:

- sales
- customers
- products and sellers
- payments
- delivery performance
- customer satisfaction

## Dataset

There are 9 related tables (raw files are in `data/raw/`):

| Table | Description |
|---|---|
| orders | Order status and purchase / delivery dates |
| order_items | Products in each order, with price and freight |
| order_payments | Payment type, installments and value |
| order_reviews | Review score and comments |
| customers | Customer id, city and state |
| sellers | Seller id, city and state |
| products | Category, size and weight |
| geolocation | Zip code prefix with latitude and longitude |
| product_category_name_translation | Portuguese to English category names |

## Project structure

```
Cart2Insights/
├── data/
│   ├── raw/                  # original Olist CSV files
│   └── cleaned/              # cleaned CSV files (output of notebook 03)
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_quality_analysis.ipynb
│   ├── 03_data_cleaning.ipynb
│   ├── 04_sql_analysis.ipynb
│   ├── 05_feature_engineering.ipynb
│   ├── 06_eda.ipynb
│   ├── 07_statistical_analysis.ipynb
│   └── 08_business_insights.ipynb
├── streamlit/
│   ├── app.py                # dashboard
│   ├── database.py           # MySQL connection
│   ├── queries.py            # SQL queries used by the dashboard
│   └── utils.py              # number formatting
└── README.md
```

## Approach

| Step | Notebook | What is done |
|---|---|---|
| Load the raw data | 01 | Load all 9 CSV files, check shape, columns and data types |
| Data quality analysis | 02 | Missing values, duplicates, wrong data types, invalid values, outliers, primary-key checks |
| Data cleaning | 03 | Handle missing values, remove duplicates, fix data types and dates, standardise city and category names, handle invalid records |
| Store data in SQL | 04 | Create the MySQL database and tables, add primary and foreign keys, load the cleaned data, verify the load |
| Feature engineering | 05 | Order value, delivery days, delivery delay, customer order count and spending, average order value, seller revenue and order count, repeat customer flag |
| EDA | 06 | Univariate, bivariate, multivariate, trend, correlation and distribution analysis |
| Statistical analysis | 07 | T-test, ANOVA and Chi-square tests |
| Business insights | 08 | 17 insights written as observation, interpretation and business impact |
| Dashboard | streamlit/ | Interactive Streamlit dashboard connected to MySQL |

## Statistical tests

Each test follows the same steps: hypothesis, choosing the test, assumptions, p-value, decision and business insight.

| Test | Question | Result |
|---|---|---|
| T-test (Welch) | Do delayed orders get lower review scores? | Yes. 2.27 vs 4.29 stars, p < 0.001, Cohen's d = -1.71 (very large effect) |
| One-way ANOVA | Does order value differ across product categories? | Yes. F = 203.4, p < 0.001, η² = 0.098 (medium effect) |
| Chi-square | Is payment method linked to order status? | Yes, but the link is very weak (Cramér's V = 0.03). Voucher orders are cancelled about 5 times more often |

## Dashboard

The Streamlit app has a sidebar menu with 6 sections:

1. **Business Overview**: total revenue, orders, customers, sellers, average order value and average review score
2. **Sales Analysis**: monthly revenue, revenue by category, top products, sales by state
3. **Customer Analysis**: customer distribution, spending bands, repeat vs new customers, top customers
4. **Seller & Product Analysis**: top sellers, seller revenue, category performance, seller ratings
5. **Delivery Analysis**: delivery time, on-time vs delayed orders, delivery by state, delay vs review score
6. **Customer Experience**: review distribution, reviews by category, rating vs delivery

The dashboard queries use SELECT / WHERE / ORDER BY, GROUP BY / HAVING, joins, subqueries, CTEs, window functions (RANK, DENSE_RANK, NTILE, running totals) and aggregations.

## Key findings

- **Growth has slowed.** Jan–Aug 2018 revenue was 140% higher than the same months of 2017, but monthly revenue stayed flat at about 1.0–1.16M during 2018.
- **Black Friday is the biggest event.** 24 Nov 2017 had 1,176 orders, about 7 times an average day.
- **Sales are concentrated in São Paulo.** SP has 42% of orders, 37% of revenue and 60% of the sellers.
- **Customers rarely come back.** 97% of customers order only once. Repeat customers spend about twice as much (308 vs 161).
- **A few sellers drive most of the revenue.** The top 10% of sellers make 67.5% of it.
- **Late delivery hurts reviews the most.** On-time orders average 4.3 stars, while orders more than a week late average about 1.7.
- **Remote regions wait longer.** The Northeast waits 20 days on average (12.7% late), compared with 10.7 days in the Southeast.
- **Freight is heavy on cheap items.** For items under 50, freight adds 47% to the price.
- **Installments raise order value.** Card orders with 7+ installments average 336, vs 96 for a single payment.

## Recommendations

1. Reduce late deliveries, especially during peak seasons and in the North and Northeast.
2. Start a retention programme (second-order offers, loyalty points), since only 3% of customers return.
3. Give key-account support to top sellers and set delivery targets for poorly rated sellers.
4. Raise order value with free-shipping thresholds, bundles and installment offers.
5. Grow sellers and delivery capacity outside São Paulo.

## How to run

### 1. Requirements

- Python 3.12
- MySQL 8

```
pip install pandas numpy matplotlib seaborn scipy mysql-connector-python python-dotenv streamlit
```

### 2. Database

Run the notebooks in order (01 to 05). Notebook 04 creates the `cart2insights_db` database and loads the cleaned data into MySQL.

### 3. Database credentials

Create a `.env` file inside the `streamlit/` folder:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_user
DB_PASSWORD=your_password
DB_NAME=cart2insights_db
```

The `.env` file is listed in `.gitignore`, so it is never uploaded.

### 4. Start the dashboard

```
cd streamlit
streamlit run app.py
```

## Tools

Python, Pandas, NumPy, Matplotlib, Seaborn, SciPy, MySQL, SQL, Streamlit
