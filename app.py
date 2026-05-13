import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Carbon Emissions & Decarbonisation Simulator", layout="wide")

def calculate_emissions(energy_mwh, renewable_share, grid_factor, process_emissions):
    fossil_energy = energy_mwh * (1 - renewable_share)
    electricity_emissions = fossil_energy * grid_factor
    total = electricity_emissions + process_emissions
    return total

def apply_decarbonisation(base_emissions, efficiency_gain, carbon_capture, offset_purchase):
    reduced = base_emissions * (1 - efficiency_gain)
    reduced = reduced * (1 - carbon_capture)
    final = max(reduced - offset_purchase, 0)
    return final

def calculate_costs(renewable_investment, efficiency_investment, carbon_price, emissions):
    capex = renewable_investment + efficiency_investment
    carbon_cost = carbon_price * emissions
    return capex + carbon_cost

st.sidebar.title("Simulation Controls")

industry = st.sidebar.selectbox(
    "Industry",
    ["Manufacturing", "Power", "Logistics", "Chemicals", "Steel"]
)

energy_mwh = st.sidebar.slider("Annual Energy Consumption (MWh)", 1000, 100000, 25000, step=1000)
renewable_share = st.sidebar.slider("Renewable Energy Share (%)", 0, 100, 25) / 100
process_emissions = st.sidebar.slider("Process Emissions (tCO2e)", 0, 50000, 12000, step=500)

grid_factor = st.sidebar.slider("Grid Emission Factor", 0.1, 1.0, 0.65, step=0.05)

st.sidebar.markdown("---")

energy_efficiency = st.sidebar.slider("Energy Efficiency Improvement (%)", 0, 50, 15) / 100
carbon_capture = st.sidebar.slider("Carbon Capture Rate (%)", 0, 80, 10) / 100
offset_purchase = st.sidebar.slider("Carbon Offsets Purchased (tCO2e)", 0, 20000, 5000, step=500)

st.sidebar.markdown("---")

carbon_price = st.sidebar.slider("Carbon Price ($/tCO2e)", 0, 250, 60)
renewable_investment = st.sidebar.slider("Renewable CAPEX ($M)", 0, 500, 120)
efficiency_investment = st.sidebar.slider("Efficiency CAPEX ($M)", 0, 300, 75)

advanced_mode = st.sidebar.toggle("Enable Net-Zero Pathway Mode")
scenario_stress = st.sidebar.toggle("Apply Stress Scenario")

base_emissions = calculate_emissions(
    energy_mwh,
    renewable_share,
    grid_factor,
    process_emissions
)

final_emissions = apply_decarbonisation(
    base_emissions,
    energy_efficiency,
    carbon_capture,
    offset_purchase
)

abatement = base_emissions - final_emissions
reduction_percent = (abatement / base_emissions) * 100 if base_emissions > 0 else 0

total_cost = calculate_costs(
    renewable_investment,
    efficiency_investment,
    carbon_price,
    final_emissions
)

if scenario_stress:
    final_emissions *= 1.08
    total_cost *= 1.12

st.title("Carbon Emissions & Decarbonisation Strategy Dashboard")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Baseline Emissions", f"{base_emissions:,.0f} tCO2e")
col2.metric("Post-Mitigation Emissions", f"{final_emissions:,.0f} tCO2e")
col3.metric("Emission Reduction", f"{reduction_percent:.1f}%")
col4.metric("Estimated Annual Cost", f"${total_cost:,.0f}M")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    waterfall = go.Figure(go.Waterfall(
        name="Emissions Flow",
        orientation="v",
        measure=["absolute", "relative", "relative", "relative", "total"],
        x=["Baseline", "Efficiency", "Carbon Capture", "Offsets", "Final"],
        y=[
            base_emissions,
            -(base_emissions * energy_efficiency),
            -(base_emissions * carbon_capture),
            -offset_purchase,
            final_emissions
        ]
    ))

    waterfall.update_layout(
        title="Emission Reduction Waterfall",
        height=450
    )

    st.plotly_chart(waterfall, use_container_width=True)

with chart_col2:
    years = np.arange(2025, 2036)

    pathway = []
    current = base_emissions

    annual_decline = 0.04

    if advanced_mode:
        annual_decline = 0.08

    for year in years:
        current = current * (1 - annual_decline)
        pathway.append(current)

    pathway_df = pd.DataFrame({
        "Year": years,
        "Projected Emissions": pathway
    })

    line_fig = px.line(
        pathway_df,
        x="Year",
        y="Projected Emissions",
        title="Net-Zero Transition Pathway"
    )

    st.plotly_chart(line_fig, use_container_width=True)

st.subheader("Scenario Benchmarking")

scenario_df = pd.DataFrame({
    "Scenario": ["Current", "Moderate Transition", "Aggressive Net-Zero", "Stress Case"],
    "Emissions": [
        base_emissions,
        base_emissions * 0.75,
        base_emissions * 0.45,
        base_emissions * 1.1
    ]
})

bar_fig = px.bar(
    scenario_df,
    x="Scenario",
    y="Emissions",
    title="Scenario Comparison"
)

st.plotly_chart(bar_fig, use_container_width=True)

st.subheader("AI-Based Strategic Recommendations")

recommendations = []

if renewable_share < 0.3:
    recommendations.append("Increase renewable procurement through PPAs or on-site solar.")

if energy_efficiency < 0.15:
    recommendations.append("Deploy industrial efficiency upgrades.")

if carbon_capture < 0.1:
    recommendations.append("Evaluate carbon capture pilots.")

if carbon_price > 100:
    recommendations.append("Accelerate decarbonisation investments.")

if reduction_percent > 50:
    recommendations.append("Current pathway aligns with aggressive net-zero targets.")

for idx, rec in enumerate(recommendations, start=1):
    st.write(f"{idx}. {rec}")

st.subheader("Simulation Output Table")

output_df = pd.DataFrame({
    "Metric": [
        "Baseline Emissions",
        "Final Emissions",
        "Abatement Achieved",
        "Reduction Percentage",
        "Carbon Cost Exposure",
        "Total Estimated Cost"
    ],
    "Value": [
        round(base_emissions, 2),
        round(final_emissions, 2),
        round(abatement, 2),
        round(reduction_percent, 2),
        round(final_emissions * carbon_price, 2),
        round(total_cost, 2)
    ]
})

st.dataframe(output_df, use_container_width=True)

st.markdown("---")
st.caption("Built using Streamlit, Plotly, NumPy, and Pandas")
