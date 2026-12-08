"""A simple air-standard Otto cycle calculator built with Streamlit."""

import streamlit as st

GAMMA = 1.4
R_AIR = 0.287  # kJ/(kg K)
CV = R_AIR / (GAMMA - 1)


def calculate_cycle(ratio, p1, t1, q_in):
    """Return state properties and performance for an air-standard Otto cycle."""
    volume_ratio = ratio ** (GAMMA - 1)
    v1 = R_AIR * t1 / p1
    v2 = v1 / ratio
    t2 = t1 * volume_ratio
    p2 = p1 * ratio**GAMMA

    t3 = t2 + q_in / CV
    p3 = p2 * t3 / t2

    t4 = t3 / volume_ratio
    p4 = p3 / ratio**GAMMA

    states = [
        {"State": 1, "Pressure (kPa)": p1, "Specific volume (m^3/kg)": v1, "Temperature (K)": t1},
        {"State": 2, "Pressure (kPa)": p2, "Specific volume (m^3/kg)": v2, "Temperature (K)": t2},
        {"State": 3, "Pressure (kPa)": p3, "Specific volume (m^3/kg)": v2, "Temperature (K)": t3},
        {"State": 4, "Pressure (kPa)": p4, "Specific volume (m^3/kg)": v1, "Temperature (K)": t4},
    ]

    q_out = CV * (t4 - t1)
    net_work = q_in - q_out
    efficiency = net_work / q_in * 100
    return states, q_out, net_work, efficiency


st.set_page_config(page_title="Otto Cycle Calculator", page_icon="⚙️")
st.title("Otto Cycle Simulator")
st.caption("Air-standard cycle using constant specific heats and gamma = 1.4.")

st.subheader("Cycle inputs")
col1, col2 = st.columns(2)
with col1:
    ratio = st.number_input("Compression ratio", min_value=1.01, value=8.0, step=0.1)
    p1 = st.number_input("Initial pressure (kPa)", min_value=0.01, value=100.0, step=10.0)
with col2:
    t1 = st.number_input("Initial temperature (K)", min_value=0.01, value=300.0, step=10.0)
    q_in = st.number_input("Heat added (kJ/kg)", min_value=0.01, value=800.0, step=10.0)

states, q_out, net_work, efficiency = calculate_cycle(ratio, p1, t1, q_in)

st.subheader("State properties")
st.table(states)

st.subheader("Cycle summary")
heat_col, work_col, efficiency_col = st.columns(3)
heat_col.metric("Heat rejected", f"{q_out:.2f} kJ/kg")
work_col.metric("Net work", f"{net_work:.2f} kJ/kg")
efficiency_col.metric("Thermal efficiency", f"{efficiency:.2f}%")
