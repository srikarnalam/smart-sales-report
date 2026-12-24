import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Smart Sales", page_icon="🛒", layout="wide")
st.title("🛒 Smart Sales Analysis System")
st.caption("Supermarket analytics • Dashboard, reports and forecasting")

sample = Path(__file__).parent / "sales.csv"
st.sidebar.header("Sales data")
upload = st.sidebar.file_uploader("Upload CSV (optional)", type=["csv"])
try:
    df = pd.read_csv(upload if upload is not None else sample)
    df.columns = df.columns.str.strip()
    required = ["Date", "Product", "Sales"]
    if not all(c in df.columns for c in required):
        st.error("CSV must contain Date, Product and Sales columns.")
        st.stop()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="mixed")
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df = df.dropna(subset=required).copy()
    df["Product"] = df["Product"].astype(str).str.strip()
    df = df[(df["Product"] != "") & (df["Sales"] >= 0)]
    df["Date"] = df["Date"].dt.normalize()
    if df.empty:
        st.error("No valid records found.")
        st.stop()
except Exception as e:
    st.error(f"Could not read CSV: {e}")
    st.stop()

page = st.sidebar.radio("Navigation", ["Dashboard", "Sales Analysis", "Inventory", "Forecasting"])
products = sorted(df["Product"].unique().tolist())
selected = st.sidebar.multiselect("Filter products", products, default=products)
if not selected:
    st.info("Select at least one product.")
    st.stop()
df = df[df["Product"].isin(selected)]
sales = df.groupby("Product", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
daily = df.groupby("Date", as_index=False)["Sales"].sum().sort_values("Date")

if page == "Dashboard":
    st.header("📊 Sales Dashboard")
    a, b, c = st.columns(3)
    a.metric("Total Sales", f"₹{df.Sales.sum():,.2f}")
    b.metric("Products", df.Product.nunique())
    c.metric("Average per record", f"₹{df.Sales.mean():,.2f}")
    st.plotly_chart(px.bar(sales, x="Product", y="Sales", color="Product", title="Product-wise Sales"), use_container_width=True)
    st.plotly_chart(px.line(daily, x="Date", y="Sales", markers=True, title="Daily Sales Trend"), use_container_width=True)
    st.subheader("Sales records")
    st.dataframe(df, use_container_width=True)
elif page == "Sales Analysis":
    st.header("📈 Sales Analysis")
    st.plotly_chart(px.bar(sales, x="Product", y="Sales", color="Product", title="Product Sales"), use_container_width=True)
    st.plotly_chart(px.pie(sales, names="Product", values="Sales", title="Sales Distribution"), use_container_width=True)
    st.success(f"Top selling product: {sales.iloc[0]['Product']}")
    st.warning(f"Lowest selling product: {sales.iloc[-1]['Product']}")
    st.dataframe(sales, use_container_width=True)
    st.divider()
    st.header("📋 Sales Reports")
    period = st.selectbox("Report type", ["Daily", "Weekly", "Monthly"])
    report = df.copy()
    if period == "Daily":
        report["Period"] = report.Date.dt.strftime("%Y-%m-%d")
    elif period == "Weekly":
        report["Period"] = report.Date.dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")
    else:
        report["Period"] = report.Date.dt.strftime("%Y-%m")
    report = report.groupby("Period", as_index=False)["Sales"].sum().sort_values("Period")
    st.dataframe(report, use_container_width=True)
    st.plotly_chart(px.bar(report, x="Period", y="Sales", color="Sales", title=f"{period} Sales Report"), use_container_width=True)
    st.download_button("Download report CSV", report.to_csv(index=False).encode("utf-8"), file_name=f"{period.lower()}_report.csv", mime="text/csv")
elif page == "Inventory":
    st.header("📦 Inventory Management")
    st.caption("Enter stock values for this session. These are not saved permanently.")
    rows = []
    for product in selected:
        st.subheader(product)
        a, b = st.columns(2)
        stock = a.number_input("Current stock", min_value=0, value=0, key=f"stock_{product}")
        level = b.number_input("Reorder level", min_value=0, value=10, key=f"level_{product}")
        rows.append({"Product": product, "Stock": stock, "Reorder Level": level,
                     "Status": "Low Stock" if stock <= level else "Available",
                     "Suggested Reorder": max(0, level + 1 - stock)})
    inv = pd.DataFrame(rows)
    st.dataframe(inv, use_container_width=True)
    st.download_button("Download inventory CSV", inv.to_csv(index=False), file_name="inventory.csv", mime="text/csv")
else:
    st.header("🔮 Sales Forecasting")
    st.caption("Simple estimate using each product's average sales per recorded day, not a guaranteed prediction.")
    days = st.slider("Future days", 1, 30, 7)
    per_day = df.groupby(["Product", "Date"], as_index=False)["Sales"].sum()
    forecast = per_day.groupby("Product", as_index=False)["Sales"].mean()
    forecast["Predicted Sales"] = (forecast["Sales"] * days).round(2)
    forecast = forecast.drop(columns=["Sales"])
    st.metric("Estimated total", f"₹{forecast['Predicted Sales'].sum():,.2f}")
    st.dataframe(forecast, use_container_width=True)
    st.plotly_chart(px.bar(forecast, x="Product", y="Predicted Sales", color="Product"), use_container_width=True)
    st.download_button("Download forecast CSV", forecast.to_csv(index=False), file_name="forecast.csv", mime="text/csv")
