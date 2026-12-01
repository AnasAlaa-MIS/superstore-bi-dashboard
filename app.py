"""
Executive BI Dashboard - Superstore Sales
Run it with:  streamlit run app.py
"""
import pandas as pd            # pandas: work with tables
import plotly.express as px    # plotly: interactive charts
import streamlit as st         # streamlit: makes the web page

# ---------------------------------------------------------------
# 1) Page setup (must be the first Streamlit command)
# ---------------------------------------------------------------
st.set_page_config(page_title="Executive BI Dashboard", page_icon="📊", layout="wide")
st.title("📊 Executive BI Dashboard - Superstore Sales")
st.caption("Source: Sample Superstore dataset (US retail orders, 2015-2018). Use the sidebar filters to explore.")

# ---------------------------------------------------------------
# 2) Load the data
# ---------------------------------------------------------------
@st.cache_data  # cache: read the file once, so the app stays fast
def load_data() -> pd.DataFrame:
    df = pd.read_csv("data/superstore.csv")  # relative path, works on any computer
    # Turn the date text into real dates
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
    df["Year"] = df["Order Date"].dt.year                                   # e.g. 2017
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()      # first day of the month
    return df

df = load_data()

# ---------------------------------------------------------------
# 3) Sidebar filters (Region, Category, Year)
# ---------------------------------------------------------------
st.sidebar.header("🔎 Filters")
# Each filter lists the unique values, all selected at the start
regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
years = st.sidebar.multiselect("Year", sorted(df["Year"].unique()), default=sorted(df["Year"].unique()))

# Keep only the rows that match all three filters
fdf = df[df["Region"].isin(regions) & df["Category"].isin(categories) & df["Year"].isin(years)]

# Empty state: if nothing is selected, show a message and stop (no crash)
if fdf.empty:
    st.warning("No data for the selected filters. Please select at least one value in each filter.")
    st.stop()

# ---------------------------------------------------------------
# 4) KPI cards
# ---------------------------------------------------------------
total_sales = fdf["Sales"].sum()
total_profit = fdf["Profit"].sum()
margin = total_profit / total_sales * 100   # profit margin % = profit / sales
orders = fdf["Order ID"].nunique()          # count each order once (an order has many rows)

# Deltas = the small change shown under each KPI.
# We compare the latest selected year with the year before it.
TARGET_MARGIN = 12.0                        # our target margin (%)
base = df[df["Region"].isin(regions) & df["Category"].isin(categories)]  # same filters, but all years
latest = max(years)
cur, prev = base[base["Year"] == latest], base[base["Year"] == latest - 1]

def pct_change(now, before):
    """Percent change vs the previous year. None if there is no previous year."""
    return None if before == 0 else f"{(now - before) / abs(before) * 100:+.1f}% vs {latest - 1}"

c1, c2, c3, c4 = st.columns(4)  # 4 columns side by side
c1.metric("Total Sales", f"${total_sales:,.0f}", pct_change(cur["Sales"].sum(), prev["Sales"].sum()))
c2.metric("Total Profit", f"${total_profit:,.0f}", pct_change(cur["Profit"].sum(), prev["Profit"].sum()))
c3.metric("Profit Margin", f"{margin:.1f}%", f"{margin - TARGET_MARGIN:+.1f} pts vs {TARGET_MARGIN:.0f}% target")
c4.metric("Orders", f"{orders:,}", pct_change(cur["Order ID"].nunique(), prev["Order ID"].nunique()))

st.divider()

# ---------------------------------------------------------------
# 5) Plotly charts
# ---------------------------------------------------------------
left, right = st.columns(2)

# Chart 1 - Trend: total sales for each month
monthly = fdf.groupby("Month", as_index=False)["Sales"].sum()
fig1 = px.line(monthly, x="Month", y="Sales", markers=True, title="Monthly Sales Trend")
left.plotly_chart(fig1, width="stretch")

# Chart 2 - Comparison: profit for each sub-category (red = loss, green = profit)
sub = fdf.groupby("Sub-Category", as_index=False)["Profit"].sum().sort_values("Profit")
fig2 = px.bar(sub, x="Profit", y="Sub-Category", orientation="h", title="Profit by Sub-Category",
              color="Profit", color_continuous_scale="RdYlGn")
right.plotly_chart(fig2, width="stretch")

left2, right2 = st.columns(2)

# Chart 3 - Share: how much each customer segment sells (donut)
seg = fdf.groupby("Segment", as_index=False)["Sales"].sum()
fig3 = px.pie(seg, names="Segment", values="Sales", hole=0.45, title="Sales Share by Segment")
left2.plotly_chart(fig3, width="stretch")

# Chart 4 - Relationship: average discount vs profit margin (one bubble per sub-category)
rel = fdf.groupby("Sub-Category").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Discount=("Discount", "mean")).reset_index()
rel["Margin %"] = rel["Profit"] / rel["Sales"] * 100
fig4 = px.scatter(rel, x="Discount", y="Margin %", size="Sales", color="Sub-Category",
                  title="Avg Discount vs Profit Margin (bubble = sales)")
right2.plotly_chart(fig4, width="stretch")

# ---------------------------------------------------------------
# 6) Automatic insight (the text changes when the filters change)
# ---------------------------------------------------------------
st.subheader("💡 Automatic Insight")
best_region = fdf.groupby("Region")["Sales"].sum().idxmax()                       # region with the most sales
best_sub = sub.iloc[-1]["Sub-Category"]                                           # last row = highest profit
worst_sub = sub.iloc[0]["Sub-Category"]                                           # first row = lowest profit
peak_month = monthly.loc[monthly["Sales"].idxmax(), "Month"].strftime("%B %Y")    # month with the most sales
high_disc_profit = fdf[fdf["Discount"] > 0.3]["Profit"].sum()                     # profit of orders with discount over 30%

st.info(
    f"- **{best_region}** is the top region by sales.\n"
    f"- Sales peaked in **{peak_month}**.\n"
    f"- **{best_sub}** is the most profitable sub-category, while **{worst_sub}** is the weakest "
    f"(profit -${abs(sub.iloc[0]['Profit']):,.0f}).\n"
    f"- Orders with discount above 30% generated **{'-' if high_disc_profit < 0 else ''}${abs(high_disc_profit):,.0f}** profit "
    f"({'a loss - consider limiting discounts' if high_disc_profit < 0 else 'still positive'}).\n"
    f"- Overall profit margin is **{margin:.1f}%**."
)

# ---------------------------------------------------------------
# 7) Download the filtered data
# ---------------------------------------------------------------
st.download_button("⬇️ Download filtered data (CSV)",
                   data=fdf.drop(columns=["Month"]).to_csv(index=False).encode("utf-8"),
                   file_name="filtered_superstore.csv", mime="text/csv")

# Show the first 100 rows (hidden until you click)
with st.expander("Preview data"):
    st.dataframe(fdf.head(100))
