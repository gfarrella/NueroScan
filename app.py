
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import plotly.graph_objects as go
import trimesh


# =========================================================
# NEUROSCAN - MRI RESEARCH VISUALISATION
# =========================================================

st.set_page_config(
    page_title="NeuroScan",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
MRI_DIR = BASE_DIR / "NeuroScan_MRI"


# =========================================================
# REGION DATA AND COLOURS
# Values are the figures currently in your project notes.
# Verify them against the original research paper.
# =========================================================

REGIONS = {
    "Superior Frontal Gyrus": {
        "colour": "#38BDF8",
        "short": "Superior frontal",
        "volume": -3.39,
        "surface_area": None,
        "axial": (0.50, 0.30, 0.20, 0.12),
        "sagittal": (0.57, 0.27, 0.25, 0.14)
    },

    "Precentral Gyrus": {
        "colour": "#34D399",
        "short": "Precentral",
        "volume": -2.79,
        "surface_area": None,
        "axial": (0.58, 0.43, 0.14, 0.13),
        "sagittal": (0.68, 0.42, 0.15, 0.14)
    },

    "Pars Opercularis": {
        "colour": "#FB923C",
        "short": "Pars opercularis",
        "volume": -4.49,
        "surface_area": -4.64,
        "axial": (0.66, 0.55, 0.15, 0.12),
        "sagittal": (0.72, 0.55, 0.15, 0.12)
    },

    "Frontal Pole": {
        "colour": "#A78BFA",
        "short": "Frontal pole",
        "volume": -4.10,
        "surface_area": -3.91,
        "axial": (0.28, 0.43, 0.16, 0.13),
        "sagittal": (0.26, 0.40, 0.18, 0.13)
    },

    "Medial Orbitofrontal Cortex": {
        "colour": "#FACC15",
        "short": "Medial OFC",
        "volume": -3.75,
        "surface_area": -2.99,
        "axial": (0.43, 0.68, 0.16, 0.11),
        "sagittal": (0.40, 0.68, 0.17, 0.11)
    },

    "Banks of Superior Temporal Sulcus": {
        "colour": "#2DD4BF",
        "short": "Banks STS",
        "volume": -4.95,
        "surface_area": None,
        "axial": (0.72, 0.68, 0.13, 0.11),
        "sagittal": (0.77, 0.68, 0.13, 0.11)
    },

    "Middle Temporal Gyrus": {
        "colour": "#F472B6",
        "short": "Middle temporal",
        "volume": None,
        "surface_area": -3.50,
        "axial": (0.76, 0.47, 0.12, 0.12),
        "sagittal": (0.80, 0.48, 0.13, 0.12)
    }
}


# =========================================================
# PAGE STYLING
# =========================================================

st.markdown("""
<style>

.stApp {
    background:
    radial-gradient(
        circle at 75% 0%,
        #14243d 0%,
        #08111f 45%,
        #060b14 100%
    );
    color: #E8F0FA;
}

[data-testid="stSidebar"] {
    background: #0b1525;
    border-right: 1px solid #20334d;
}

h1, h2, h3 {
    color: #F2F7FF;
}

p, li, label {
    color: #C7D3E3;
}

div[data-testid="stMetric"] {
    background: #101f33;
    border: 1px solid #263d59;
    padding: 14px;
    border-radius: 12px;
}

.region-card {
    background: #101f33;
    border: 1px solid #263d59;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 10px;
}

.muted {
    color: #91A4BD;
    font-size: 0.86rem;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# MRI IMAGE LOADING
# =========================================================

def load_image_from_zip(zip_bytes, filenames):

    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:

            for requested in filenames:

                for item in archive.namelist():

                    if Path(item).name.lower() == requested.lower():

                        image_data = archive.read(item)

                        return Image.open(
                            io.BytesIO(image_data)
                        ).convert("RGB")

    except Exception:
        return None

    return None


def get_mri_image(
    age_group,
    view,
    zip_bytes=None,
    uploaded_files=None
):

    filenames = [
        f"{age_group}_{view}.PNG",
        f"{age_group}_{view}.png",
        f"{age_group}_{view}.JPG",
        f"{age_group}_{view}.jpg",
        f"{age_group}_{view}.jpeg"
    ]

    # Check individual uploads first.
    if uploaded_files:

        for uploaded in uploaded_files:

            if Path(uploaded.name).name.lower() in [
                x.lower() for x in filenames
            ]:

                try:
                    return Image.open(uploaded).convert("RGB")
                except Exception:
                    pass

    # Check uploaded ZIP.
    if zip_bytes:

        image = load_image_from_zip(
            zip_bytes,
            filenames
        )

        if image is not None:
            return image

    # Check project folder.
    for filename in filenames:

        path = MRI_DIR / filename

        if path.exists():

            try:
                return Image.open(path).convert("RGB")
            except Exception:
                pass

    return None


# =========================================================
# COLOUR-CODED MRI OVERLAYS
# =========================================================

def hex_to_rgb(colour):

    colour = colour.lstrip("#")

    return tuple(
        int(colour[i:i+2], 16)
        for i in (0, 2, 4)
    )


def create_mri_overlay(
    image,
    view,
    selected_regions,
    visibility
):

    base = image.convert("RGBA")

    overlay = Image.new(
        "RGBA",
        base.size,
        (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(overlay, "RGBA")

    width, height = base.size

    try:

        font = ImageFont.truetype(
            "DejaVuSans.ttf",
            max(11, int(min(width, height) * 0.025))
        )

    except Exception:

        font = ImageFont.load_default()

    for name in selected_regions:

        info = REGIONS[name]

        x, y, rx, ry = info[view]

        cx = int(x * width)
        cy = int(y * height)

        radius_x = max(8, int(rx * width / 2))
        radius_y = max(8, int(ry * height / 2))

        rgb = hex_to_rgb(info["colour"])

        fill = (
            *rgb,
            int(65 + visibility * 65)
        )

        outline = (*rgb, 245)

        # Translucent coloured region marker.
        draw.ellipse(
            (
                cx - radius_x,
                cy - radius_y,
                cx + radius_x,
                cy + radius_y
            ),
            fill=fill,
            outline=outline,
            width=max(2, int(min(width, height) * 0.006))
        )

        # Region label.
        label = info["short"]

        text_x = min(
            cx + radius_x + 5,
            width - int(width * 0.28)
        )

        text_y = max(
            4,
            min(cy - radius_y, height - 25)
        )

        bbox = draw.textbbox(
            (text_x, text_y),
            label,
            font=font
        )

        draw.rounded_rectangle(
            (
                bbox[0] - 3,
                bbox[1] - 2,
                bbox[2] + 3,
                bbox[3] + 2
            ),
            radius=4,
            fill=(5, 12, 25, 215)
        )

        draw.text(
            (text_x, text_y),
            label,
            font=font,
            fill=(*rgb, 255)
        )

    return Image.alpha_composite(
        base,
        overlay
    ).convert("RGB")


# =========================================================
# RESEARCH DATA
# =========================================================

def get_research_value(region, measure):

    if measure == "Brain volume":
        return REGIONS[region]["volume"]

    return REGIONS[region]["surface_area"]


def research_chart(regions, measure):

    valid = []

    for region in regions:

        value = get_research_value(
            region,
            measure
        )

        if value is not None:

            valid.append((region, value))

    if not valid:
        return None

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=[value for _, value in valid],
            y=[region for region, _ in valid],
            orientation="h",
            marker_color=[
                REGIONS[region]["colour"]
                for region, _ in valid
            ],
            text=[
                f"{value:.2f}%"
                for _, value in valid
            ],
            textposition="outside",
            hovertemplate=(
                "%{y}<br>"
                "Reported difference: %{x:.2f}%"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=max(300, len(valid) * 55),
        xaxis_title="Reported group-level difference (%)",
        yaxis=dict(autorange="reversed"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=60, t=15, b=15)
    )

    return fig


# =========================================================
# 3D BRAIN VIEWER
# =========================================================

def load_brain_mesh(filename):

    path = BASE_DIR / filename

    if not path.exists():
        return None

    try:

        mesh = trimesh.load(
            str(path),
            force="mesh"
        )

        if isinstance(mesh, trimesh.Scene):

            mesh = trimesh.util.concatenate(
                tuple(mesh.geometry.values())
            )

        return mesh

    except Exception:
        return None


def show_3d_brain():

    left = load_brain_mesh("lh-nih3d.stl")
    right = load_brain_mesh("rh-nih3d.stl")

    if left is None and right is None:

        st.warning(
            "Add lh-nih3d.stl and rh-nih3d.stl "
            "beside app.py to display the 3D brain."
        )

        return

    fig = go.Figure()

    for mesh, name in [
        (left, "Left hemisphere"),
        (right, "Right hemisphere")
    ]:

        if mesh is None:
            continue

        vertices = np.asarray(mesh.vertices)
        faces = np.asarray(mesh.faces)

        # Reduce face count if needed for browser performance.
        if len(faces) > 50000:

            step = max(1, len(faces) // 50000)

            faces = faces[::step]

        fig.add_trace(
            go.Mesh3d(
                x=vertices[:, 0],
                y=vertices[:, 1],
                z=vertices[:, 2],
                i=faces[:, 0],
                j=faces[:, 1],
                k=faces[:, 2],
                color="#9AA9BD",
                opacity=0.93,
                name=name,
                hoverinfo="name"
            )
        )

    fig.update_layout(
        template="plotly_dark",
        height=570,
        scene=dict(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            aspectmode="data",
            bgcolor="rgba(0,0,0,0)",
            camera=dict(
                eye=dict(x=1.6, y=1.6, z=1.15)
            )
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(
            orientation="h",
            y=1.02
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"scrollZoom": True}
    )


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

st.sidebar.markdown("# 🧠 NeuroScan")

st.sidebar.caption(
    "MRI Research Visualisation Prototype"
)

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "MRI Region Viewer",
        "3D Brain",
        "Research Data",
        "Participant Demo",
        "Methodology"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### Project files")

mri_zip = st.sidebar.file_uploader(
    "Upload MRI image ZIP",
    type=["zip"]
)

individual_mris = st.sidebar.file_uploader(
    "Or upload individual MRI images",
    type=["png", "jpg", "jpeg"],
    accept_multiple_files=True
)

participant_csv = st.sidebar.file_uploader(
    "Upload dummy participant CSV",
    type=["csv"]
)

zip_bytes = (
    mri_zip.getvalue()
    if mri_zip is not None
    else None
)


# =========================================================
# MAIN HEADER
# =========================================================

st.title("NeuroScan")

st.caption(
    "Visualising published research on adolescent "
    "e-cigarette exposure and brain structure"
)

st.markdown(
    '<p class="muted">Research visualisation only • '
    'Not a medical device • Not for diagnosis or '
    'individual prediction</p>',
    unsafe_allow_html=True
)


# =========================================================
# OVERVIEW PAGE
# =========================================================

if page == "Overview":

    st.subheader("Project Overview")

    st.write(
        "NeuroScan is a computational visualisation "
        "prototype designed to make published MRI research "
        "on adolescent e-cigarette use and brain structure "
        "easier to explore."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Research regions", "7")
    col2.metric("MRI measures", "2")
    col3.metric("Simulation display", "1–5 years")

    st.markdown("### Project features")

    left, right = st.columns(2)

    with left:

        st.markdown("#### MRI Region Viewer")

        st.write(
            "Colour-coded region markers and labels "
            "displayed directly over axial and sagittal "
            "reference MRI images."
        )

        st.markdown("#### Research Data")

        st.write(
            "Separate cortical surface-area and "
            "brain-volume findings."
        )

    with right:

        st.markdown("#### 3D Brain")

        st.write(
            "Interactive left and right hemisphere "
            "models that can be rotated."
        )

        st.markdown("#### Participant Demo")

        st.write(
            "Dummy participant records and a "
            "1–5 year display selector."
        )

    st.warning(
        "The MRI overlays are approximate visual markers. "
        "They do not represent exact pixel-level segmentation "
        "or measured changes in an individual MRI scan."
    )


# =========================================================
# MRI REGION VIEWER
# =========================================================

elif page == "MRI Region Viewer":

    st.subheader("MRI Region Viewer")

    controls, viewer = st.columns([1, 2])

    with controls:

        age_group = st.selectbox(
            "Reference MRI",
            [
                "12F",
                "12M",
                "14F",
                "16F",
                "17M",
                "18F",
                "18M"
            ]
        )

        view_choice = st.radio(
            "MRI view",
            ["Axial", "Sagittal"],
            horizontal=True
        )

        measure = st.radio(
            "Research measure",
            ["Brain volume", "Surface area"],
            horizontal=True
        )

        available_regions = [
            name
            for name in REGIONS
            if get_research_value(name, measure) is not None
        ]

        selected_regions = st.multiselect(
            "Regions to display",
            available_regions,
            default=available_regions
        )

        visibility = st.slider(
            "Overlay visibility",
            0.25,
            1.0,
            0.72,
            0.05
        )

    view = view_choice.lower()

    image = get_mri_image(
        age_group,
        view,
        zip_bytes,
        individual_mris
    )

    with viewer:

        if image is None:

            st.info(
                f"No {age_group} {view} MRI image was found. "
                "Upload your MRI ZIP in the sidebar or add "
                "the correctly named image to NeuroScan_MRI."
            )

        else:

            if selected_regions:

                marked_image = create_mri_overlay(
                    image,
                    view,
                    selected_regions,
                    visibility
                )

            else:

                marked_image = image

            st.image(
                marked_image,
                use_container_width=True,
                caption=(
                    f"{age_group} reference MRI — "
                    f"{view_choice} view"
                )
            )

    st.markdown("### Region colour key")

    columns = st.columns(2)

    for index, name in enumerate(selected_regions):

        info = REGIONS[name]

        value = get_research_value(name, measure)

        with columns[index % 2]:

            st.markdown(
                f"""
                <div class="region-card">
                    <span style="color:{info['colour']};font-size:22px">●</span>
                    <b>{name}</b>
                    <br>
                    <span class="muted">
                        Reported group-level difference:
                        {value:.2f}%
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.caption(
        "The markers indicate approximate areas for visual "
        "communication. They are not atlas-registered "
        "anatomical segmentations."
    )


# =========================================================
# 3D BRAIN PAGE
# =========================================================

elif page == "3D Brain":

    st.subheader("Interactive 3D Brain")

    st.write(
        "Explore the overall left and right hemisphere "
        "surfaces. Drag to rotate and use the scroll wheel "
        "to zoom."
    )

    show_3d_brain()

    st.info(
        "The STL files contain surface geometry but do not "
        "currently include labelled cortical regions. "
        "The MRI overlays and 3D surfaces are therefore "
        "shown separately rather than placing unverified "
        "region patches on the 3D brain."
    )


# =========================================================
# RESEARCH DATA PAGE
# =========================================================

elif page == "Research Data":

    st.subheader("Research Findings")

    st.write(
        "The two MRI measurement types are displayed "
        "separately."
    )

    surface_tab, volume_tab = st.tabs(
        [
            "Cortical Surface Area",
            "Brain Volume"
        ]
    )

    with surface_tab:

        surface_regions = [
            name
            for name in REGIONS
            if REGIONS[name]["surface_area"] is not None
        ]

        surface_df = pd.DataFrame([
            {
                "Region": name,
                "Reported difference (%)":
                    REGIONS[name]["surface_area"]
            }
            for name in surface_regions
        ])

        st.dataframe(
            surface_df,
            hide_index=True,
            use_container_width=True
        )

        fig = research_chart(
            surface_regions,
            "Surface area"
        )

        if fig is not None:
            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with volume_tab:

        volume_regions = [
            name
            for name in REGIONS
            if REGIONS[name]["volume"] is not None
        ]

        volume_df = pd.DataFrame([
            {
                "Region": name,
                "Reported difference (%)":
                    REGIONS[name]["volume"]
            }
            for name in volume_regions
        ])

        st.dataframe(
            volume_df,
            hide_index=True,
            use_container_width=True
        )

        fig = research_chart(
            volume_regions,
            "Brain volume"
        )

        if fig is not None:
            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.caption(
        "These values are taken from the figures currently "
        "entered in the project notes. Check them against "
        "the original research before final submission."
    )


# =========================================================
# PARTICIPANT DEMO PAGE
# =========================================================

elif page == "Participant Demo":

    st.subheader("Participant Demonstration")

    st.warning(
        "Dummy data only. This page does not estimate "
        "individual brain changes or health risk."
    )

    if participant_csv is not None:

        try:
            data = pd.read_csv(participant_csv)

        except Exception as error:

            st.error(
                f"Unable to read CSV: {error}"
            )

            data = pd.DataFrame()

    else:

        data = pd.DataFrame({
            "Participant ID": [
                "TS001",
                "TS002",
                "TS003",
                "TS004",
                "TS005"
            ],
            "Age": [
                12, 13, 14, 15, 16
            ],
            "Record type": [
                "Dummy demo",
                "Dummy demo",
                "Dummy demo",
                "Dummy demo",
                "Dummy demo"
            ]
        })

    if not data.empty:

        id_column = next(
            (
                column
                for column in [
                    "Participant ID",
                    "Participant_ID",
                    "ID",
                    "Code"
                ]
                if column in data.columns
            ),
            None
        )

        if id_column:

            participant_ids = (
                data[id_column]
                .dropna()
                .astype(str)
                .tolist()
            )

            selected_id = st.selectbox(
                "Participant code",
                participant_ids
            )

            record = data[
                data[id_column].astype(str) == selected_id
            ].iloc[0]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Participant",
                selected_id
            )

            age_column = next(
                (
                    column
                    for column in data.columns
                    if column.lower() == "age"
                ),
                None
            )

            col2.metric(
                "Age",
                str(record[age_column])
                if age_column
                else "Not supplied"
            )

            col3.metric(
                "Record type",
                "Dummy data"
            )

        else:

            st.info(
                "The CSV does not contain a recognised "
                "participant ID column."
            )

            st.dataframe(
                data,
                use_container_width=True
            )

    else:

        st.info("No participant records loaded.")

    st.markdown("### Simulation display")

    year = st.slider(
        "Select display year",
        1,
        5,
        1
    )

    st.write(
        f"Currently viewing **Year {year}**."
    )

    st.write(
        "The research percentages remain at their "
        "reported values. Changing the year does not "
        "multiply or predict biological changes."
    )

    st.markdown("#### Surface area")

    st.dataframe(
        pd.DataFrame([
            {
                "Region": name,
                "Reported difference": f"{value:.2f}%"
            }
            for name, value in [
                (name, REGIONS[name]["surface_area"])
                for name in REGIONS
                if REGIONS[name]["surface_area"] is not None
            ]
        ]),
        hide_index=True,
        use_container_width=True
    )

    st.markdown("#### Brain volume")

    st.dataframe(
        pd.DataFrame([
            {
                "Region": name,
                "Reported difference": f"{value:.2f}%"
            }
            for name, value in [
                (name, REGIONS[name]["volume"])
                for name in REGIONS
                if REGIONS[name]["volume"] is not None
            ]
        ]),
        hide_index=True,
        use_container_width=True
    )


# =========================================================
# METHODOLOGY PAGE
# =========================================================

elif page == "Methodology":

    st.subheader("Methodology and Limitations")

    st.markdown("""
### Data basis

- Published group-level MRI research values entered into the prototype.
- Reference MRI images used as visual backgrounds.
- Dummy participant records used to demonstrate the interface.

### MRI colour overlays

- Each selected brain region has a consistent colour.
- A translucent marker and label are drawn directly over the MRI image.
- Marker positions are approximate visual callouts.
- The prototype does not perform MRI segmentation or calculate regional measurements from the image.

### 3D brain model

- The left and right STL files display the overall brain surface.
- The current STL files do not contain labelled cortical parcels.
- Region-specific 3D overlays require an appropriately registered atlas and annotation data.

### Limitations

- NeuroScan is not a diagnostic tool.
- It does not predict an individual's future brain structure.
- The 1–5 year selector is a display control, not a validated biological progression model.
- The research percentages represent group-level findings and must not be interpreted as individual outcomes.

### Future development

An age-appropriate brain atlas registered to the MRI reference images could be incorporated to improve the anatomical positioning of the region overlays.
""")

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "NeuroScan | Educational research prototype | "
    "Approximate MRI overlays are for visual explanation only."
)
