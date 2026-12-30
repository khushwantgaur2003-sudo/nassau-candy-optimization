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

# Score balancing lead-time reduction and normalized profit delta
profit_scale = max(filtered["Profit_Delta"].abs().max(), 1.0) if not filtered.empty else 1.0
filtered["Composite_Score"] = (
    speed_weight * filtered["Lead_Reduction_Pct"]
    + (1.0 - speed_weight) * (filtered["Profit_Delta"] / profit_scale * 100.0)
)
filtered = filtered.sort_values("Composite_Score", ascending=False)

tab1, tab2, tab3, tab4 = st.tabs([
    "Factory Optimization Simulator",
    "What-If Scenario Analysis",
    "Recommendation Dashboard",
    "Risk & Impact Panel",
])

with tab1:
    st.subheader("Predicted Performance Across Candidate Factories")
    st.dataframe(
        filtered[[
            "Current_Factory", "Candidate_Factory", "Region", "Ship Mode",
            "Current_Lead_Days", "Sim_Lead_Days", "Lead_Reduction_Pct", "Profit_Delta", "Composite_Score"
        ]].head(20),
        use_container_width=True,
    )

with tab2:
    st.subheader("Current vs. Recommended Lead Time")
    if not filtered.empty:
        chart_df = filtered.groupby("Candidate_Factory")[["Current_Lead_Days", "Sim_Lead_Days"]].mean()
        st.bar_chart(chart_df)

with tab3:
    st.subheader("Ranked Reassignment Suggestions")
    st.dataframe(filtered.head(15), use_container_width=True)
    st.caption("Model Evaluation Summary")
    st.dataframe(metrics_df, use_container_width=True)

with tab4:
    st.subheader("Profit Impact Alerts & High-Risk Warnings")
    risky = filtered[filtered["Profit_Delta"] < 0]
    if risky.empty:
        st.success("No negative profit-impact reassignments in the current filter.")
    else:
        st.warning(f"{len(risky)} candidate routes show negative Profit_Delta — review before shifting.")
        st.dataframe(risky[["Candidate_Factory", "Region", "Ship Mode", "Lead_Reduction_Pct", "Profit_Delta"]], use_container_width=True)
    st.caption("Route Clusters")
    st.dataframe(clusters_df, use_container_width=True)
