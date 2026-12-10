
from pathlib import Path
import struct

import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from PIL import Image

# ============================================================
# NEUROSCAN - STRIPE YOUNG SCIENTIST 2027
# ============================================================

st.set_page_config(
    page_title="NeuroScan",
    page_icon="🧠",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

# ============================================================
# RESEARCH DATA
# Provisional values from project working notes.
# Verify against original research papers before submission.
# ============================================================

REGIONS = {
    "Superior Frontal Gyrus": {
        "volume": -3.39,
        "surface_area": None,
        "colour": "#38BDF8"
    },
    "Precentral Gyrus": {
        "volume": -2.79,
        "surface_area": None,
        "colour": "#34D399"
    },
    "Pars Opercularis": {
        "volume": -4.49,
        "surface_area": -4.64,
        "colour": "#FB923C"
    },
    "Frontal Pole": {
        "volume": -4.10,
        "surface_area": -3.91,
        "colour": "#A78BFA"
    },
    "Medial Orbitofrontal Cortex": {
        "volume": -3.75,
        "surface_area": -2.99,
        "colour": "#FACC15"
    },
    "Banks of Superior Temporal Sulcus": {
        "volume": -4.95,
        "surface_area": None,
        "colour": "#2DD4BF"
    },
    "Middle Temporal Gyrus": {
        "volume": None,
        "surface_area": -3.50,
        "colour": "#F472B6"
    }
}

# ============================================================
# DESIGN
# ============================================================

st.markdown("""
<style>
.stApp {
    background: radial-gradient(
        circle at 15% 0%,
        #14233e 0%,
        #091321 45%,
        #070d18 100%
    );
    color: #e8f0ff;
}

section[data-testid="stSidebar"] {
    background: #0b1525;
}

h1, h2, h3 {
    color: #eef6ff;
}

div[data-testid="stMetric"] {
    background: #101f33;
    border: 1px solid #263d5c;
    padding: 14px;
    border-radius: 14px;
}

div[data-testid="stExpander"] {
    border: 1px solid #263d5c;
    border-radius: 12px;
}

.panel {
    background: #101d30;
    border: 1px solid #243b59;
    border-radius: 15px;
    padding: 18px;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# FILE MANAGEMENT
# ============================================================

def find_asset(filename):
    locations = [
        BASE_DIR / filename,
        BASE_DIR / "assets" / filename,
        BASE_DIR / "MRI" / filename,
        BASE_DIR / "NeuroScan_MRI" / filename
    ]

    for location in locations:
        if location.exists():
            return location

    return None


# ============================================================
# STL READER
# ============================================================

def read_stl(data):
    """Read binary or ASCII STL brain surface files."""

    if len(data) >= 84:

        triangle_count = struct.unpack(
            "<I", data[80:84]
        )[0]

        if 84 + triangle_count * 50 == len(data):

            vertices = []
            faces = []
            offset = 84

            for _ in range(triangle_count):

                offset += 12
                triangle = []

                for _ in range(3):

                    vertex = struct.unpack(
                        "<fff",
                        data[offset:offset + 12]
                    )

                    triangle.append(vertex)
                    offset += 12

                offset += 2

                start = len(vertices)
                vertices.extend(triangle)

                faces.append([
                    start,
                    start + 1,
                    start + 2
                ])

            return (
                np.asarray(vertices, dtype=float),
                np.asarray(faces, dtype=int)
            )

    # ASCII STL fallback

    try:

        lines = data.decode(
            "utf-8",
            errors="ignore"
        ).splitlines()

        vertices = []

        for line in lines:

            parts = line.strip().split()

            if len(parts) == 4 and parts[0].lower() == "vertex":

                vertices.append([
                    float(parts[1]),
                    float(parts[2]),
                    float(parts[3])
                ])

        if len(vertices) >= 3 and len(vertices) % 3 == 0:

            vertices = np.asarray(vertices, dtype=float)

            faces = np.arange(
                len(vertices)
            ).reshape(-1, 3)

            return vertices, faces

    except Exception:
        pass

    raise ValueError(
        "Unable to read STL file. Please check the uploaded file."
    )


def add_brain_mesh(fig, data, name, colour):

    vertices, faces = read_stl(data)

    fig.add_trace(go.Mesh3d(
        x=vertices[:, 0],
        y=vertices[:, 1],
        z=vertices[:, 2],
        i=faces[:, 0],
        j=faces[:, 1],
        k=faces[:, 2],
        color=colour,
        opacity=0.95,
        name=name,
        flatshading=False,
        hovertemplate=name + "<extra></extra>"
    ))


def create_brain_figure(left_data, right_data):

    fig = go.Figure()

    if left_data is not None:

        add_brain_mesh(
            fig,
            left_data,
            "Left hemisphere",
            "#69BFFF"
        )

    if right_data is not None:

        add_brain_mesh(
            fig,
            right_data,
            "Right hemisphere",
            "#9B8CFF"
        )

    fig.update_layout(
        height=600,
        paper_bgcolor="#0b1525",
        plot_bgcolor="#0b1525",
        font=dict(color="#e8f0ff"),
        margin=dict(l=0, r=0, t=25, b=0),
        scene=dict(
            bgcolor="#0b1525",
            aspectmode="data",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            camera=dict(
                eye=dict(x=1.6, y=1.6, z=1.0)
            )
        )
    )

    return fig


# ============================================================
# NAVIGATION
# ============================================================

st.sidebar.markdown("# 🧠 NEUROSCAN")
st.sidebar.caption("MRI Research Visualisation")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "MRI Viewer",
        "3D Brain Mapping",
        "Monthly Simulation",
        "Region Explorer",
        "Participant Data",
        "Research & Methodology"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Stripe Young Scientist and Technology Exhibition 2027"
)

st.title("NEUROSCAN")

st.caption(
    "Visualising published MRI research on adolescent "
    "e-cigarette use and brain structure"
)

st.warning(
    "Research prototype only. This is not a diagnostic tool "
    "and does not predict an individual's brain development."
)

# ============================================================
# UPLOAD PROJECT FILES
# ============================================================

with st.expander("UPLOAD PROJECT FILES"):

    left_upload = st.file_uploader(
        "Left hemisphere STL",
        type=["stl", "xml"],
        key="left_brain"
    )

    right_upload = st.file_uploader(
        "Right hemisphere STL",
        type=["stl", "xml"],
        key="right_brain"
    )

    mri_uploads = st.file_uploader(
        "MRI images - axial and sagittal",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="mri_images"
    )

    csv_upload = st.file_uploader(
        "Participant dataset CSV",
        type=["csv"],
        key="participant_csv"
    )

# ============================================================
# LOAD BRAIN FILES
# ============================================================

left_path = find_asset("lh-nih3d.stl.xml")
right_path = find_asset("rh-nih3d.stl.xml")

if left_upload is not None:
    left_data = left_upload.getvalue()
elif left_path is not None:
    left_data = left_path.read_bytes()
else:
    left_data = None

if right_upload is not None:
    right_data = right_upload.getvalue()
elif right_path is not None:
    right_data = right_path.read_bytes()
else:
    right_data = None

# ============================================================
# PARTICIPANT DATA
# ============================================================

demo_data = pd.DataFrame([
    {
        "Participant_ID": "D001",
        "Age": 12,
        "Group": "Synthetic demonstration"
    },
    {
        "Participant_ID": "D002",
        "Age": 14,
        "Group": "Synthetic demonstration"
    },
    {
        "Participant_ID": "D003",
        "Age": 16,
        "Group": "Synthetic demonstration"
    },
    {
        "Participant_ID": "D004",
        "Age": 17,
        "Group": "Synthetic demonstration"
    },
    {
        "Participant_ID": "D005",
        "Age": 18,
        "Group": "Synthetic demonstration"
    }
])

if csv_upload is not None:

    try:
        participant_data = pd.read_csv(csv_upload)

    except Exception as error:

        st.error(f"CSV error: {error}")
        participant_data = demo_data

else:

    participant_data = demo_data

# ============================================================
# OVERVIEW PAGE
# ============================================================

if page == "Overview":

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Research regions",
        len(REGIONS)
    )

    col2.metric(
        "MRI images uploaded",
        len(mri_uploads or [])
    )

    col3.metric(
        "Participant records",
        len(participant_data)
    )

    st.header("Project Overview")

    st.write("""
    NeuroScan is a computational research visualisation
    prototype exploring how findings from published human
    MRI research on adolescent e-cigarette use can be
    presented through brain images, regional measurements
    and interactive data displays.

    The prototype separates cortical surface-area findings
    from brain-volume findings and uses synthetic
    demonstration participant records.
    """)

    st.subheader("Research Regions")

    for name, details in REGIONS.items():

        st.markdown(
            f"<span style='color:{details['colour']}'>●</span> "
            f"{name}",
            unsafe_allow_html=True
        )

# ============================================================
# MRI VIEWER
# ============================================================

elif page == "MRI Viewer":

    st.header("MRI Reference Viewer")

    if mri_uploads:

        columns = st.columns(2)

        for index, uploaded_file in enumerate(mri_uploads):

            with columns[index % 2]:

                try:

                    image = Image.open(uploaded_file)

                    st.image(
                        image,
                        caption=uploaded_file.name,
                        use_container_width=True
                    )

                except Exception:

                    st.error(
                        f"Unable to display {uploaded_file.name}"
                    )

    else:

        st.info(
            "Upload your MRI reference images above."
        )

        st.markdown("""
        Example image files:

        - 12F_Axial.PNG
        - 12F_Sagittal.PNG
        - 14F_Axial.PNG
        - 14F_Sagittal.PNG
        - 16F_Axial.PNG
        - 16F_Sagittal.PNG
        - 18F_Axial.PNG
        - 18F_Sagittal.PNG
        """)

    st.caption(
        "Reference image display only. No MRI segmentation "
        "or diagnosis is performed."
    )

# ============================================================
# 3D BRAIN MAPPING
# ============================================================

elif page == "3D Brain Mapping":

    st.header("3D Brain Model")

    if left_data is not None or right_data is not None:

        try:

            brain_fig = create_brain_figure(
                left_data,
                right_data
            )

            st.plotly_chart(
                brain_fig,
                use_container_width=True
            )

        except Exception as error:

            st.error(f"Brain model error: {error}")

    else:

        st.info(
            "Upload both hemisphere STL files to display "
            "the 3D brain model."
        )

    st.subheader("Regional Colour Key")

    for name, details in REGIONS.items():

        st.markdown(
            f"<span style='color:{details['colour']}'>●</span> "
            f"{name}",
            unsafe_allow_html=True
        )

    st.warning(
        "The STL files contain surface geometry only, "
        "not anatomical region labels. The colour key is "
        "not a validated anatomical overlay. A compatible "
        "labelled brain atlas and registration are required "
        "to position the regions accurately."
    )

# ============================================================
# SIX-MONTH SIMULATION
# ============================================================

elif page == "Monthly Simulation":

    st.header("Six-Month Research Visualisation")

    measure = st.radio(
        "Select measurement",
        [
            "Brain Volume",
            "Cortical Surface Area"
        ],
        horizontal=True
    )

    month = st.slider(
        "Select illustrative month",
        min_value=0,
        max_value=6,
        value=0
    )

    if measure == "Brain Volume":
        value_key = "volume"
    else:
        value_key = "surface_area"

    fraction = month / 6

    results = []

    for name, details in REGIONS.items():

        final_value = details[value_key]

        if final_value is not None:

            illustrative_value = final_value * fraction

            results.append({
                "Region": name,
                "Published group difference (%)": final_value,
                "Illustrative display (%)": illustrative_value,
                "Colour": details["colour"]
            })

    results_df = pd.DataFrame(results)

    st.metric(
        "Selected timeline point",
        f"Month {month} of 6"
    )

    st.info(
        "This slider proportionally scales the reported "
        "group-level percentage from zero to its full value. "
        "It is an illustrative display, not measured monthly "
        "biological change or an individual prediction."
    )

    if not results_df.empty:

        chart = go.Figure()

        chart.add_trace(go.Bar(
            x=results_df["Illustrative display (%)"],
            y=results_df["Region"],
            orientation="h",
            marker_color=results_df["Colour"],
            hovertemplate=(
                "%{y}<br>%{x:.2f}%<extra></extra>"
            )
        ))

        chart.update_layout(
            height=450,
            paper_bgcolor="#0b1525",
            plot_bgcolor="#0b1525",
            font=dict(color="#e8f0ff"),
            xaxis_title="Illustrative scaled display (%)",
            yaxis_title="",
            margin=dict(l=10, r=10, t=25, b=20)
        )

        st.plotly_chart(
            chart,
            use_container_width=True
        )

        st.dataframe(
            results_df.drop(columns=["Colour"]).round(2),
            use_container_width=True,
            hide_index=True
        )

    st.subheader("Calculation")

    st.latex(
        r"\text{Illustrative value}="
        r"\text{Reported percentage}\times"
        r"\frac{\text{Selected month}}{6}"
    )

# ============================================================
# REGION EXPLORER
# ============================================================

elif page == "Region Explorer":

    st.header("Brain Region Explorer")

    selected_region = st.selectbox(
        "Choose a brain region",
        list(REGIONS.keys())
    )

    details = REGIONS[selected_region]

    st.markdown(
        f"<h2 style='color:{details['colour']}'>"
        f"{selected_region}</h2>",
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    volume = details["volume"]
    surface_area = details["surface_area"]

    col1.metric(
        "Volume difference",
        "Not supplied"
        if volume is None
        else f"{volume:.2f}%"
    )

    col2.metric(
        "Surface-area difference",
        "Not supplied"
        if surface_area is None
        else f"{surface_area:.2f}%"
    )

    st.subheader("All Regional Values")

    table_rows = []

    for name, data in REGIONS.items():

        table_rows.append({
            "Brain Region": name,
            "Volume (%)": data["volume"],
            "Surface Area (%)": data["surface_area"]
        })

    st.dataframe(
        pd.DataFrame(table_rows),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Verify all provisional research values against "
        "the original published studies."
    )

# ============================================================
# PARTICIPANT DATA
# ============================================================

elif page == "Participant Data":

    st.header("Participant Dataset")

    st.caption(
        "Synthetic demonstration records only. Do not upload "
        "identifiable patient records or real personal health data."
    )

    st.dataframe(
        participant_data,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download synthetic demonstration CSV",
        demo_data.to_csv(index=False).encode("utf-8"),
        file_name="neuroscan_synthetic_demo.csv",
        mime="text/csv"
    )

    st.info(
        "This prototype displays synthetic or de-identified "
        "data. It does not calculate an individual's health risk."
    )

# ============================================================
# RESEARCH AND METHODOLOGY
# ============================================================

elif page == "Research & Methodology":

    st.header("Research & Methodology")

    st.subheader("Research approach")

    st.write("""
    NeuroScan aims to translate findings from published
    human MRI research into a computational visualisation.

    The project displays regional brain-volume findings
    separately from cortical surface-area findings.
    """)

    st.subheader("Monthly visualisation")

    st.write("""
    The monthly slider scales the reported group-level
    percentage for visual exploration. It does not establish
    a month-by-month biological trajectory.
    """)

    st.subheader("MRI images and 3D model")

    st.write("""
    MRI images are displayed as reference images.

    STL files provide brain surface geometry. Anatomical
    overlays require a compatible labelled atlas or
    parcellation registered to the same brain surface.
    """)

    st.subheader("Participant data")

    st.write("""
    Synthetic demonstration records are used in this
    prototype. Identifiable patient information should
    not be uploaded.
    """)

    st.subheader("Validation")

    st.write("""
    Every regional percentage, sample description,
    age range and interpretation must be checked
    against the original published research papers
    before competition submission.
    """)

# ============================================================
# END OF NEUROSCAN
# ============================================================
