import pandas as pd
import streamlit as st

st.set_page_config(page_title="Nassau Candy Factory Optimizer", layout="wide")
st.title("Factory Reallocation & Shipping Optimization System")

rec_df = pd.read_csv("nassau_reallocation_recommendations.csv")
metrics_df = pd.read_csv("nassau_model_metrics.csv")
clusters_df = pd.read_csv("nassau_route_clusters.csv")

# Sidebar filters
products = sorted(rec_df["Product Name"].unique())
regions = ["All"] + sorted(rec_df["Region"].unique())
modes = ["All"] + sorted(rec_df["Ship Mode"].unique())

selected_product = st.sidebar.selectbox("Select Product", products)
selected_region = st.sidebar.selectbox("Region", regions)
selected_mode = st.sidebar.selectbox("Ship Mode", modes)
speed_weight = st.sidebar.slider("Optimization Priority (0 = Profit, 1 = Speed)", 0.0, 1.0, 0.6, 0.05)

filtered = rec_df[rec_df["Product Name"] == selected_product].copy()
if selected_region != "All":
    filtered = filtered[filtered["Region"] == selected_region]
if selected_mode != "All":
    filtered = filtered[filtered["Ship Mode"] == selected_mode]

profit_scale = max(filtered["Profit_Delta"].abs().max(), 1.0) if not filtered.empty else 1.0
filtered["Composite_Score"] = (
    speed_weight * filtered["Lead_Reduction_Pct"]
    + (1.0 - speed_weight) * (filtered["Profit_Delta"] / profit_scale * 100.0)
)
filtered = filtered.sort_values("Composite_Score", ascending=False)

# Top KPI Row
c1, c2, c3, c4 = st.columns(4)
c1.metric("Candidate Options", len(filtered))
c2.metric("Avg Lead Reduction", f"{filtered['Lead_Reduction_Pct'].mean():.2f}%" if not filtered.empty else "0.00%")
c3.metric("Best Lead Reduction", f"{filtered['Lead_Reduction_Pct'].max():.2f}%" if not filtered.empty else "0.00%")
c4.metric("Avg Profit Delta", f"${filtered['Profit_Delta'].mean():,.2f}" if not filtered.empty else "$0.00")

st.info(
    "Data Quality Note: Raw Order Date to Ship Date gaps in the source CSV span 904 to 1,642 days "
    "(synthetic date offset), so ML training and reallocation simulations use Haversine distance + ship-mode lead times."
)

# Visual Overview (Charts Side-by-Side)
col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Current vs. Simulated Lead Time (Days)")
    if not filtered.empty:
        st.bar_chart(filtered.groupby("Candidate_Factory")[["Current_Lead_Days", "Sim_Lead_Days"]].mean())
with col_b:
    st.subheader("Profit Delta by Candidate Factory ($)")
    if not filtered.empty:
        st.bar_chart(filtered.groupby("Candidate_Factory")[["Profit_Delta"]].mean())

# Tables Section
st.subheader("Factory Optimization Simulator & Ranked Suggestions")
st.dataframe(
    filtered[[
        "Current_Factory", "Candidate_Factory", "Region", "Ship Mode",
        "Orders", "Current_Lead_Days", "Sim_Lead_Days", "Lead_Reduction_Pct",
        "Profit_Delta", "Composite_Score"
    ]].head(20),
    use_container_width=True,
)

col_t1, col_t2 = st.columns(2)
with col_t1:
    st.subheader("Model Evaluation (RMSE / MAE / R²)")
    st.dataframe(metrics_df, use_container_width=True)
with col_t2:
    st.subheader("Route Clusters Summary")
    st.dataframe(clusters_df.groupby("Route_Cluster")[["Orders", "Avg_Distance_km", "Avg_Lead_Time", "Total_Profit"]].mean().round(2), use_container_width=True)

st.subheader("Risk & Impact Panel (Negative Profit Alerts)")
risky = filtered[filtered["Profit_Delta"] < 0]
if risky.empty:
    st.success("No negative profit-impact reassignments in the current filter.")
else:
    st.warning(f"{len(risky)} candidate routes show negative Profit_Delta — review before shifting.")
    st.dataframe(risky[["Candidate_Factory", "Region", "Ship Mode", "Lead_Reduction_Pct", "Profit_Delta"]], use_container_width=True)
