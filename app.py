
import sys
import subprocess
import importlib.util

# Automatically install missing packages
required_packages = {
    "streamlit": "streamlit",
    "pandas": "pandas",
    "plotly": "plotly",
    "numpy": "numpy"
}

for module, package in required_packages.items():
    if importlib.util.find_spec(module) is None:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", package
        ])

import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np



# -----------------------------
# PAGE SETTINGS
# -----------------------------
st.set_page_config(
    page_title="NeuroScan",
    page_icon="🧠",
    layout="wide"
)

# -----------------------------
# COLOURS
# -----------------------------
COLOURS = {
    "Superior Frontal Gyrus": "#36C5F0",
    "Pars Opercularis": "#FF9F43",
    "Medial Orbitofrontal Cortex": "#F6D365",
    "Precentral Gyrus": "#39D98A",
    "Frontal Pole": "#A78BFA",
    "Banks of the Superior Temporal Sulcus": "#2DD4BF",
    "Middle Temporal Gyrus": "#F472B6"
}

# -----------------------------
# RESEARCH DATA
# Check these values against your original papers.
# -----------------------------
surface_area = pd.DataFrame({
    "Region": [
        "Pars Opercularis",
        "Medial Orbitofrontal Cortex",
        "Frontal Pole",
        "Middle Temporal Gyrus"
    ],
    "Difference (%)": [-4.64, -2.99, -3.91, -3.50]
})

brain_volume = pd.DataFrame({
    "Region": [
        "Superior Frontal Gyrus",
        "Pars Opercularis",
        "Medial Orbitofrontal Cortex",
        "Precentral Gyrus",
        "Frontal Pole",
        "Banks of the Superior Temporal Sulcus"
    ],
    "Difference (%)": [-3.39, -4.49, -3.75, -2.79, -4.10, -4.95]
})

all_regions = [
    "Superior Frontal Gyrus",
    "Pars Opercularis",
    "Medial Orbitofrontal Cortex",
    "Precentral Gyrus",
    "Frontal Pole",
    "Banks of the Superior Temporal Sulcus",
    "Middle Temporal Gyrus"
]

# -----------------------------
# DARK WEBSITE DESIGN
# -----------------------------
st.markdown("""
<style>
.stApp {
    background-color: #080D18;
    color: #EAF1FF;
}
section[data-testid="stSidebar"] {
    background-color: #101A2D;
    border-right: 1px solid #263957;
}
h1, h2, h3 {
    color: #F4F7FF;
}
p, label {
    color: #C6D1E4;
}
.hero {
    padding: 30px;
    border-radius: 18px;
    background: linear-gradient(120deg, #10213B, #20234A);
    border: 1px solid #29456C;
    margin-bottom: 20px;
}
.eyebrow {
    color: #51D5F5;
    letter-spacing: 3px;
    font-size: 12px;
    font-weight: bold;
}
.panel {
    background: #101A2D;
    border: 1px solid #263957;
    padding: 18px;
    border-radius: 14px;
}
.note {
    color: #91A4C3;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# SIDEBAR
# -----------------------------
st.sidebar.markdown("# 🧠 NeuroScan")
st.sidebar.caption("Adolescent brain research visualisation")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Home",
        "Brain Regions",
        "Research Data",
        "Simulation",
        "Methodology"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Stripe Young Scientist & Technology Exhibition 2027")
st.sidebar.caption("Research prototype")

# -----------------------------
# CHART STYLE
# -----------------------------
def style_chart(fig, height=400):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DCE7FA"),
        margin=dict(l=15, r=15, t=35, b=15),
        xaxis=dict(gridcolor="#263957"),
        yaxis=dict(gridcolor="#263957")
    )
    return fig

# -----------------------------
# HOME PAGE
# -----------------------------
if page == "Home":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">STRIPE YOUNG SCIENTIST 2027</div>
        <h1 style="font-size:48px; margin-bottom:5px;">NeuroScan</h1>
        <p style="font-size:18px;">
        Exploring published MRI research on adolescent e-cigarette use
        and brain structure through computational visualisation.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    col1.metric("Brain regions", "7")
    col2.metric("Research measures", "2")
    col3.metric("Visualisation", "Interactive")

    st.markdown("## Project Overview")

    left, right = st.columns([1.3, 1])

    with left:
        st.write("""
        NeuroScan explores how findings from published human MRI research
        can be translated into an interactive computational visualisation.

        The project examines reported differences in two separate measures:

        - Cortical surface area
        - Brain volume

        Users can explore the selected brain regions, compare research
        findings and view an illustrative timeline.
        """)

    with right:
        st.markdown("""
        <div class="panel">
        <h3>Research focus</h3>
        <p>Adolescent brain structure</p>
        <p>Published MRI findings</p>
        <p>Regional surface-area differences</p>
        <p>Regional volume differences</p>
        </div>
        """, unsafe_allow_html=True)

    st.info(
        "NeuroScan is an educational research prototype. "
        "It does not diagnose, screen or predict outcomes for individuals."
    )

# -----------------------------
# BRAIN REGIONS PAGE
# -----------------------------
elif page == "Brain Regions":

    st.title("Brain Region Explorer")
    st.write(
        "Explore the seven anatomical regions selected for the NeuroScan project."
    )

    selected_region = st.selectbox(
        "Select a brain region",
        all_regions
    )

    colour = COLOURS[selected_region]

    st.markdown(
        f"""
        <div style="
            background:#101A2D;
            border:1px solid {colour};
            border-left:8px solid {colour};
            padding:22px;
            border-radius:14px;
            margin-top:15px;">
            <h2>{selected_region}</h2>
            <p>Selected NeuroScan research region</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Region colour key")

    for region in all_regions:
        st.markdown(
            f"<span style='color:{COLOURS[region]};font-size:18px;'>"
            f"●</span> **{region}**",
            unsafe_allow_html=True
        )

    st.warning(
        "The colour key identifies the regions in the project. "
        "Accurate positioning and colouring on a 3D brain requires "
        "a compatible labelled anatomical atlas."
    )

# -----------------------------
# RESEARCH DATA PAGE
# -----------------------------
elif page == "Research Data":

    st.title("Research Data")
    st.write(
        "Explore cortical surface-area and brain-volume findings separately."
    )

    tab1, tab2 = st.tabs([
        "Cortical Surface Area",
        "Brain Volume"
    ])

    with tab1:

        st.subheader("Cortical Surface Area")

        fig = px.bar(
            surface_area,
            x="Region",
            y="Difference (%)",
            color="Region",
            color_discrete_map=COLOURS,
            title="Reported surface-area differences"
        )

        fig.update_traces(
            hovertemplate="%{x}<br>%{y:.2f}%<extra></extra>"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        st.dataframe(
            surface_area,
            use_container_width=True,
            hide_index=True
        )

    with tab2:

        st.subheader("Brain Volume")

        fig = px.bar(
            brain_volume,
            x="Region",
            y="Difference (%)",
            color="Region",
            color_discrete_map=COLOURS,
            title="Reported brain-volume differences"
        )

        fig.update_traces(
            hovertemplate="%{x}<br>%{y:.2f}%<extra></extra>"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        st.dataframe(
            brain_volume,
            use_container_width=True,
            hide_index=True
        )

    st.warning(
        "The percentages currently entered are provisional project values. "
        "Check each value, region and comparison against the original research paper "
        "before using the website for your competition submission."
    )

# -----------------------------
# SIMULATION PAGE
# -----------------------------
elif page == "Simulation":

    st.title("Illustrative Simulation")
    st.write(
        "Explore how a published research percentage can be displayed "
        "across a visual timeline."
    )

    measure = st.selectbox(
        "Choose a research measure",
        ["Brain Volume", "Cortical Surface Area"]
    )

    data = brain_volume if measure == "Brain Volume" else surface_area

    region = st.selectbox(
        "Choose a brain region",
        data["Region"].tolist()
    )

    result = data[data["Region"] == region].iloc[0]
    published_difference = float(result["Difference (%)"])

    st.metric(
        "Research-associated difference entered",
        f"{published_difference:.2f}%"
    )

    months = st.slider(
        "Illustrative display period (months)",
        min_value=0,
        max_value=60,
        value=24,
        step=6
    )

    month_values = list(range(0, months + 1, 6))

    if month_values[-1] != months:
        month_values.append(months)

    display_values = [
        published_difference * (month / 60)
        for month in month_values
    ]

    timeline = pd.DataFrame({
        "Illustrative month": month_values,
        "Display value (%)": display_values
    })

    fig = px.line(
        timeline,
        x="Illustrative month",
        y="Display value (%)",
        markers=True,
        title="Illustrative display of the selected research value"
    )

    fig.update_traces(
        line=dict(color="#36C5F0", width=4),
        marker=dict(size=9)
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    st.warning(
        "This timeline uses a simple mathematical interpolation for display. "
        "It does not represent measured month-by-month brain changes, "
        "biological development or an individual prediction."
    )

# -----------------------------
# METHODOLOGY PAGE
# -----------------------------
elif page == "Methodology":

    st.title("Methodology")

    st.subheader("Project Aim")

    st.write("""
    NeuroScan aims to translate findings from published human MRI research
    into an accessible computational visualisation of selected brain regions.
    """)

    st.subheader("Research Measures")

    st.markdown("""
    **Cortical surface area**

    The amount of surface area across the cerebral cortex.

    **Brain volume**

    The volume measurement reported for a brain region.
    """)

    st.subheader("Data and Visualisation")

    st.markdown("""
    - Research values are entered from published studies.
    - Surface-area and volume findings are stored separately.
    - The region explorer uses a consistent colour key.
    - The timeline is an illustrative display, not a biological prediction.
    - Any example participant data should be synthetic demonstration data.
    """)

    st.subheader("Limitations")

    st.markdown("""
    - Group-level research findings do not describe every individual.
    - A reported association does not establish causation.
    - Study results depend on the sample and methods used.
    - A 3D surface mesh alone does not identify anatomical regions.
    - Accurate regional overlays require a compatible labelled atlas.
    """)

    st.subheader("Research Verification")

    st.write("""
    Before the competition submission, verify each percentage against
    the original paper and record its citation, sample size, age range,
    comparison groups and statistical significance.
    """)

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.caption(
    "NeuroScan | Student research prototype | "
    "Not a medical device or diagnostic tool"
)
