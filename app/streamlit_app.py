"""
Rayleigh Batch Distillation Simulator - Streamlit App
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import json
import time
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rayleigh.config import SimulationConfig, ComponentData, NRTLParams
from rayleigh.wrapper import RayleighSimulator
from rayleigh.results import SimulationResults

# =============================================================================
# Page Config
# =============================================================================

st.set_page_config(
    page_title="Rayleigh Distillation",
    page_icon="🧪",
    layout="wide",
)

st.title("🧪 Rayleigh Batch Distillation Simulator")
st.markdown("*Chloroform - Methanol - Acetone ternary system*")

# =============================================================================
# Sidebar - Configuration
# =============================================================================

st.sidebar.header("⚙️ Configuration")

# Operating conditions
st.sidebar.subheader("Operating Conditions")
pressure_atm = st.sidebar.slider("Pressure [atm]", 0.5, 3.0, 1.0, 0.1)
heat_duty_kw = st.sidebar.slider("Heat Duty [kW]", 10.0, 100.0, 40.0, 5.0)
initial_charge = st.sidebar.slider("Initial Charge [kmol]", 0.5, 5.0, 1.0, 0.1)

# Initial composition
st.sidebar.subheader("Initial Composition")
x1 = st.sidebar.slider("Chloroform", 0.0, 1.0, 0.20, 0.01)
x2 = st.sidebar.slider("Methanol", 0.0, 1.0 - x1, 0.30, 0.01)
x3 = 1.0 - x1 - x2
st.sidebar.write(f"Acetone: {x3:.2f}")

if x3 < 0:
    st.sidebar.error("Composition must sum to 1!")

# Simulation settings
st.sidebar.subheader("Simulation")
t_final = st.sidebar.slider("Simulation Time [s]", 100, 5000, 1000, 100)
start_mode = st.sidebar.radio("Start Mode", ["Cold (300 K)", "Bubble Point"])
enthalpy_model = st.sidebar.radio("Enthalpy Model", ["Excess", "Ideal"])

# =============================================================================
# Load Default Component Data
# =============================================================================

@st.cache_data
def load_component_data():
    """Load default component and NRTL data."""
    components = [
        ComponentData(
            name="Chloroform", T_boiling_K=334.33, H_vap_J_kmol=2.95e7,
            Cp_vap_J_kmol_K=6.89e4, Cp_liq_J_kmol_K=1.17e5,
            antoine_A=146.43, antoine_B=-7792.3, antoine_C=-20.614,
            antoine_D=0.024578, antoine_E=1
        ),
        ComponentData(
            name="Methanol", T_boiling_K=337.85, H_vap_J_kmol=3.53e7,
            Cp_vap_J_kmol_K=4.64e4, Cp_liq_J_kmol_K=8.91e4,
            antoine_A=81.768, antoine_B=-6876.0, antoine_C=-8.7078,
            antoine_D=7.1926e-6, antoine_E=2
        ),
        ComponentData(
            name="Acetone", T_boiling_K=329.44, H_vap_J_kmol=2.96e7,
            Cp_vap_J_kmol_K=8.05e4, Cp_liq_J_kmol_K=1.34e5,
            antoine_A=69.006, antoine_B=-5599.6, antoine_C=-7.0985,
            antoine_D=6.2237e-6, antoine_E=2
        ),
    ]
    
    nrtl = NRTLParams(
        C=[
            [0.0, 2736.86, 228.457],
            [-1244.03, 0.0, 222.645],
            [-643.277, 184.701, 0.0]
        ],
        alpha=[
            [0.0, 0.095, 0.3043],
            [0.095, 0.0, 0.3084],
            [0.3043, 0.3084, 0.0]
        ]
    )
    
    return components, nrtl

@st.cache_data
def load_azeotropes():
    """Load azeotrope data."""
    azeotrope_path = Path(__file__).parent.parent / "data" / "azeotropes.json"
    if azeotrope_path.exists():
        with open(azeotrope_path) as f:
            return json.load(f)
    return None

# =============================================================================
# Run Simulation
# =============================================================================

def build_config(components, nrtl):
    """Build simulation config from UI inputs."""
    return SimulationConfig(
        t_final=float(t_final),
        dt_output=1.0,
        pressure_Pa=pressure_atm * 101325.0,
        heat_duty_W=heat_duty_kw * 1000.0,
        initial_charge_kmol=initial_charge,
        initial_temperature_K=300.0,
        x0=[x1, x2, x3],
        enthalpy_model="ideal" if enthalpy_model == "Ideal" else "excess",
        start_mode="cold" if "Cold" in start_mode else "bubble",
        components=components,
        nrtl=nrtl,
    )

components, nrtl = load_component_data()
azeotropes = load_azeotropes()

# Run button
if st.sidebar.button("🚀 Run Simulation", type="primary"):
    if x3 < 0:
        st.error("Invalid composition!")
    else:
        config = build_config(components, nrtl)
        
        with st.spinner("Running simulation..."):
            try:
                simulator = RayleighSimulator()
                results = simulator.run(config)
                st.session_state["results"] = results
                st.session_state["config"] = config
                st.success(f"✅ Simulation complete! Final time: {results.final_time:.1f}s")
            except FileNotFoundError as e:
                st.error(f"❌ {e}")
                st.info("Run `make build` to compile the Fortran code first.")
            except Exception as e:
                st.error(f"❌ Simulation failed: {e}")

# =============================================================================
# Display Results
# =============================================================================

# Button callbacks - executed BEFORE widgets render
def go_first():
    st.session_state["t_idx"] = 0
    st.session_state["playing"] = False

def go_last():
    if "results" in st.session_state:
        st.session_state["t_idx"] = len(st.session_state["results"].time) - 1
    st.session_state["playing"] = False

def toggle_play():
    st.session_state["playing"] = not st.session_state.get("playing", False)

def on_slider_change():
    # Stop animation when user manually moves slider
    st.session_state["playing"] = False

if "results" in st.session_state:
    results: SimulationResults = st.session_state["results"]
    config: SimulationConfig = st.session_state["config"]
    max_idx = len(results.time) - 1

    # Initialize t_idx if not present
    if "t_idx" not in st.session_state:
        st.session_state["t_idx"] = 0

    # Auto-play animation - increment BEFORE slider widget is created
    if st.session_state.get("playing", False):
        current_idx = st.session_state.get("t_idx", 0)
        if current_idx < max_idx:
            st.session_state["t_idx"] = current_idx + 1
        else:
            st.session_state["playing"] = False

    # Clamp t_idx to valid range
    st.session_state["t_idx"] = max(0, min(st.session_state["t_idx"], max_idx))

    # Time slider for animation
    st.subheader("📊 Results")

    # Animation controls - use on_click callbacks instead of if st.button()
    anim_col1, anim_col2, anim_col3, anim_col4 = st.columns([1, 1, 3, 1])
    with anim_col1:
        st.button("⏮️", key="first", on_click=go_first)
    with anim_col2:
        play_pause = "⏸️" if st.session_state.get("playing", False) else "▶️"
        st.button(play_pause, key="play_pause", on_click=toggle_play)
    with anim_col3:
        t_idx = st.slider(
            "Time",
            0, max_idx,
            key="t_idx",
            format="%.0f",
            on_change=on_slider_change
        )
    with anim_col4:
        st.button("⏭️", key="last", on_click=go_last)

    # Get current state for visualization
    current_t = results.time[t_idx]
    state = results.at_time(current_t)

    # Trigger rerun for animation AFTER all visualizations
    # This must be at the very end of the results block
    
    # ==========================================================================
    # Synoptic View
    # ==========================================================================
    
    st.subheader("🏭 Process Synoptic")
    
    syn_col1, syn_col2 = st.columns([2, 1])
    
    with syn_col1:
        # Create synoptic figure
        fig_syn = go.Figure()
        
        # Reboiler vessel
        fig_syn.add_shape(
            type="rect", x0=0.3, y0=0.2, x1=0.7, y1=0.7,
            line=dict(color="black", width=2),
            fillcolor="lightblue",
        )
        
        # Liquid level (proportional to U)
        u_frac = state["U"] / config.initial_charge_kmol
        liquid_top = 0.2 + 0.5 * min(u_frac, 1.0)
        fig_syn.add_shape(
            type="rect", x0=0.3, y0=0.2, x1=0.7, y1=liquid_top,
            fillcolor="royalblue", line=dict(width=0),
        )
        
        # Vapor space
        fig_syn.add_shape(
            type="rect", x0=0.3, y0=liquid_top, x1=0.7, y1=0.7,
            fillcolor="lightyellow", line=dict(width=0),
        )
        
        # Vapor outlet arrow
        fig_syn.add_annotation(
            x=0.5, y=0.85, ax=0.5, ay=0.72,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=2, arrowsize=2, arrowwidth=2,
            arrowcolor="orange"
        )
        
        # Heat input arrow
        fig_syn.add_annotation(
            x=0.5, y=0.05, ax=0.5, ay=0.18,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=2, arrowsize=2, arrowwidth=2,
            arrowcolor="red"
        )
        
        # Labels
        fig_syn.add_annotation(x=0.5, y=0.92, text=f"<b>V = {state['V']:.4f} kmol/s</b>",
                               showarrow=False, font=dict(size=14))
        fig_syn.add_annotation(x=0.5, y=0.02, text=f"<b>Q = {config.heat_duty_W/1000:.0f} kW</b>",
                               showarrow=False, font=dict(size=14, color="red"))
        fig_syn.add_annotation(x=0.5, y=0.45, text=f"<b>T = {state['T']:.1f} K</b>",
                               showarrow=False, font=dict(size=16))
        fig_syn.add_annotation(x=0.5, y=0.38, text=f"U = {state['U']:.3f} kmol",
                               showarrow=False, font=dict(size=12))
        
        # Vapor composition
        y_text = "<br>".join([f"y<sub>{i+1}</sub>={state['y'][i]:.3f}" for i in range(3)])
        fig_syn.add_annotation(x=0.85, y=0.85, text=y_text,
                               showarrow=False, font=dict(size=11), align="left")
        
        # Liquid composition
        x_text = "<br>".join([f"x<sub>{i+1}</sub>={state['x'][i]:.3f}" for i in range(3)])
        fig_syn.add_annotation(x=0.15, y=0.35, text=x_text,
                               showarrow=False, font=dict(size=11), align="right")
        
        fig_syn.update_layout(
            xaxis=dict(visible=False, range=[0, 1]),
            yaxis=dict(visible=False, range=[0, 1], scaleanchor="x"),
            width=500, height=400,
            margin=dict(l=20, r=20, t=30, b=20),
            title=f"t = {current_t:.1f} s"
        )
        
        st.plotly_chart(fig_syn, width='content')
    
    with syn_col2:
        # Current state table
        st.markdown("**Current State**")
        st.metric("Time", f"{current_t:.1f} s")
        st.metric("Temperature", f"{state['T']:.2f} K")
        st.metric("Liquid Holdup", f"{state['U']:.4f} kmol")
        st.metric("Vapor Flow", f"{state['V']:.5f} kmol/s")
    
    # ==========================================================================
    # Time Series Plots
    # ==========================================================================
    
    st.subheader("📈 Time Series")
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=["Temperature", "Liquid Holdup", "Liquid Composition", "Vapor Composition"]
    )
    
    # Temperature
    fig.add_trace(go.Scatter(x=results.time, y=results.temperature, name="T",
                             line=dict(color="red")), row=1, col=1)
    fig.add_vline(x=current_t, line_dash="dash", line_color="gray", row=1, col=1)
    
    # Holdup
    fig.add_trace(go.Scatter(x=results.time, y=results.charge, name="U",
                             line=dict(color="blue")), row=1, col=2)
    fig.add_vline(x=current_t, line_dash="dash", line_color="gray", row=1, col=2)
    
    # Liquid composition
    colors = px.colors.qualitative.Set1
    for i, comp in enumerate(components):
        fig.add_trace(go.Scatter(x=results.time, y=results.x[:, i], name=f"x {comp.name}",
                                 line=dict(color=colors[i])), row=2, col=1)
    fig.add_vline(x=current_t, line_dash="dash", line_color="gray", row=2, col=1)
    
    # Vapor composition
    for i, comp in enumerate(components):
        fig.add_trace(go.Scatter(x=results.time, y=results.y[:, i], name=f"y {comp.name}",
                                 line=dict(color=colors[i]), showlegend=False), row=2, col=2)
    fig.add_vline(x=current_t, line_dash="dash", line_color="gray", row=2, col=2)
    
    fig.update_layout(height=600, showlegend=True)
    fig.update_xaxes(title_text="Time [s]")
    fig.update_yaxes(title_text="T [K]", row=1, col=1)
    fig.update_yaxes(title_text="U [kmol]", row=1, col=2)
    fig.update_yaxes(title_text="Mole fraction", row=2, col=1)
    fig.update_yaxes(title_text="Mole fraction", row=2, col=2)
    
    st.plotly_chart(fig, width='stretch')
    
    # ==========================================================================
    # Ternary Diagram
    # ==========================================================================
    
    st.subheader("🔺 Ternary Diagram")
    
    fig_tern = go.Figure()
    
    # Trajectory - liquid
    fig_tern.add_trace(go.Scatterternary(
        a=results.x[:, 0],
        b=results.x[:, 1],
        c=results.x[:, 2],
        mode="lines",
        name="Liquid (x)",
        line=dict(color="blue", width=2),
    ))
    
    # Trajectory - vapor
    fig_tern.add_trace(go.Scatterternary(
        a=results.y[:, 0],
        b=results.y[:, 1],
        c=results.y[:, 2],
        mode="lines",
        name="Vapor (y)",
        line=dict(color="orange", width=2),
    ))
    
    # Current point
    fig_tern.add_trace(go.Scatterternary(
        a=[state["x"][0]],
        b=[state["x"][1]],
        c=[state["x"][2]],
        mode="markers",
        name=f"Current (t={current_t:.0f}s)",
        marker=dict(size=15, color="red", symbol="circle"),
    ))
    
    # Initial point
    fig_tern.add_trace(go.Scatterternary(
        a=[config.x0[0]],
        b=[config.x0[1]],
        c=[config.x0[2]],
        mode="markers",
        name="Initial",
        marker=dict(size=12, color="green", symbol="diamond"),
    ))
    
    # Azeotropes
    if azeotropes:
        for az in azeotropes.get("binary_azeotropes", []):
            fig_tern.add_trace(go.Scatterternary(
                a=[az["x"][0]], b=[az["x"][1]], c=[az["x"][2]],
                mode="markers",
                name=f"Az ({az['pair'][0][:3]}-{az['pair'][1][:3]})",
                marker=dict(size=10, color="purple", symbol="x"),
            ))
        for az in azeotropes.get("ternary_azeotropes", []):
            fig_tern.add_trace(go.Scatterternary(
                a=[az["x"][0]], b=[az["x"][1]], c=[az["x"][2]],
                mode="markers",
                name="Ternary Az",
                marker=dict(size=12, color="black", symbol="star"),
            ))
    
    fig_tern.update_layout(
        ternary=dict(
            sum=1,
            aaxis=dict(title="Chloroform", min=0, linewidth=2),
            baxis=dict(title="Methanol", min=0, linewidth=2),
            caxis=dict(title="Acetone", min=0, linewidth=2),
        ),
        height=600,
    )
    
    st.plotly_chart(fig_tern, width='stretch')

    # Animation rerun - must be at the very end after all visualizations render
    if st.session_state.get("playing", False):
        time.sleep(0.1)
        st.rerun()

else:
    st.info("👈 Configure parameters and click **Run Simulation** to start.")
    
    # Show example ternary diagram
    st.subheader("🔺 Ternary Diagram (Example)")
    
    fig_example = go.Figure()
    
    # Just show azeotropes
    azeotropes = load_azeotropes()
    if azeotropes:
        for az in azeotropes.get("binary_azeotropes", []):
            fig_example.add_trace(go.Scatterternary(
                a=[az["x"][0]], b=[az["x"][1]], c=[az["x"][2]],
                mode="markers+text",
                text=[f"{az['T_K']:.1f}K"],
                textposition="top center",
                name=f"{az['pair'][0][:3]}-{az['pair'][1][:3]} ({az['type']})",
                marker=dict(size=12, symbol="diamond"),
            ))
        for az in azeotropes.get("ternary_azeotropes", []):
            fig_example.add_trace(go.Scatterternary(
                a=[az["x"][0]], b=[az["x"][1]], c=[az["x"][2]],
                mode="markers+text",
                text=[f"{az['T_K']:.1f}K"],
                textposition="top center",
                name=f"Ternary ({az['type']})",
                marker=dict(size=15, color="red", symbol="star"),
            ))
    
    # Initial composition marker
    fig_example.add_trace(go.Scatterternary(
        a=[x1], b=[x2], c=[x3],
        mode="markers",
        name="Initial composition",
        marker=dict(size=15, color="green", symbol="circle"),
    ))
    
    fig_example.update_layout(
        ternary=dict(
            sum=1,
            aaxis=dict(title="Chloroform", min=0, linewidth=2),
            baxis=dict(title="Methanol", min=0, linewidth=2),
            caxis=dict(title="Acetone", min=0, linewidth=2),
        ),
        height=500,
    )
    
    st.plotly_chart(fig_example, width='stretch')

# =============================================================================
# Footer
# =============================================================================

st.markdown("---")
st.markdown(
    "*ENSGTI 2017-2018 • Clara Leroux & Younes Ajeddig • "
    "Supervised by Prof. J.M. Reneaume*"
)
