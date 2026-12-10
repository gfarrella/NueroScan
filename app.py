
# NeuroScan | Stripe Young Scientist 2027 — educational demonstration prototype
import io, re, zipfile, warnings
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image

warnings.filterwarnings('ignore')

st.set_page_config(
    page_title='NeuroScan | Research Dashboard',
    page_icon='🧠',
    layout='wide'
)

st.markdown('''
<style>
.stApp {
    background: linear-gradient(135deg,#07111f,#101d33);
    color: #eef4ff;
}
[data-testid="stSidebar"] {
    background: #0b1729;
}
h1,h2,h3 {
    color: #edf4ff!important;
}
p,label,li {
    color: #c8d6ea;
}
div[data-testid="stMetric"] {
    background: #142640;
    border: 1px solid #294666;
    padding: 14px;
    border-radius: 12px;
}
.note {
    color: #9eb4d0;
    font-size: 13px;
}
</style>
''', unsafe_allow_html=True)

# --------------------------------------------------
# RESEARCH VALUES
# --------------------------------------------------

SA = {
    'Pars Opercularis': -4.64,
    'Medial Orbitofrontal Cortex': -2.99,
    'Frontal Pole': -3.91,
    'Middle Temporal Gyrus': -3.50
}

VOL = {
    'Superior Frontal Gyrus': -3.39,
    'Pars Opercularis': -4.49,
    'Medial Orbitofrontal Cortex': -3.75,
    'Precentral Gyrus': -2.79,
    'Frontal Pole': -4.10,
    'Banks of Superior Temporal Sulcus': -4.95
}

COLOURS = {
    'Superior Frontal Gyrus': '#4389ff',
    'Precentral Gyrus': '#36c99a',
    'Pars Opercularis': '#ff963d',
    'Frontal Pole': '#a78bfa',
    'Medial Orbitofrontal Cortex': '#f4d35e',
    'Banks of Superior Temporal Sulcus': '#38c9d6',
    'Middle Temporal Gyrus': '#f278b7'
}

ATLAS_NAMES = {
    'parsopercularis': 'Pars Opercularis',
    'medialorbitofrontal': 'Medial Orbitofrontal Cortex',
    'frontalpole': 'Frontal Pole',
    'middletemporal': 'Middle Temporal Gyrus',
    'superiorfrontal': 'Superior Frontal Gyrus',
    'precentral': 'Precentral Gyrus',
    'bankssts': 'Banks of Superior Temporal Sulcus'
}


# --------------------------------------------------
# CSV HELPERS
# --------------------------------------------------

def get_col(df, choices):
    lookup = {
        str(c).lower().strip(): c
        for c in df.columns
    }

    for x in choices:
        if x.lower() in lookup:
            return lookup[x.lower()]

    return None


# --------------------------------------------------
# MRI IMAGE HELPERS
# --------------------------------------------------

def parse_name(name):
    stem = Path(name).stem

    pid = re.search(
        r'(TS\s*[-_]?\s*\d+|C\s*[-_]?\s*\d+)',
        stem,
        re.I
    )

    orient = (
        'Axial' if re.search('axial', stem, re.I)
        else 'Sagittal' if re.search('sagittal', stem, re.I)
        else 'Coronal' if re.search('coronal', stem, re.I)
        else None
    )

    ag = re.search(r'(\d{1,2})\s*([fm])', stem, re.I)

    if pid and orient:
        return (
            'participant',
            re.sub(r'[^A-Z0-9]', '', pid.group(1).upper()),
            orient
        ), None

    if ag and orient:
        return (
            'reference',
            int(ag.group(1)),
            ag.group(2).upper(),
            orient
        ), None

    return None, None


def load_zip(upload):
    out = {}

    if upload:
        with zipfile.ZipFile(upload) as z:
            for n in z.namelist():
                parsed, _ = parse_name(n)

                if parsed and n.lower().endswith(
                    ('.png', '.jpg', '.jpeg', '.webp')
                ):
                    try:
                        out[parsed] = Image.open(
                            io.BytesIO(z.read(n))
                        ).convert('RGB')
                    except Exception:
                        pass

    return out


def nearest(scans, age, gender, orient):
    opts = [
        (
            abs(k[1] - age) + (0 if k[2] == gender else 100),
            k,
            img
        )
        for k, img in scans.items()
        if k[0] == 'reference' and k[3] == orient
    ]

    if not opts:
        return None, None

    _, k, img = min(opts, key=lambda x: x[0])

    return img, (k[1], k[2])


# --------------------------------------------------
# CHART STYLING
# --------------------------------------------------

def dark(fig, height=500):
    fig.update_layout(
        paper_bgcolor='#0b1729',
        plot_bgcolor='#0b1729',
        font_color='white',
        height=height,
        margin=dict(l=20, r=20, t=55, b=20)
    )

    return fig


# --------------------------------------------------
# INTERACTIVE 3D BRAIN ATLAS
# --------------------------------------------------

def make_atlas():

    try:
        import nibabel as nib
        from mne.datasets import fetch_fsaverage
        from mne import read_labels_from_annot

        root = Path(
            fetch_fsaverage(verbose=False)
        ) / 'fsaverage'

        fig = go.Figure()

        for hemi, shift in [('lh', -72), ('rh', 72)]:

            verts, faces = nib.freesurfer.read_geometry(
                str(root / 'surf' / f'{hemi}.pial')
            )

            # Base hemisphere surface
            fig.add_trace(
                go.Mesh3d(
                    x=verts[:, 0] + shift,
                    y=verts[:, 1],
                    z=verts[:, 2],
                    i=faces[:, 0],
                    j=faces[:, 1],
                    k=faces[:, 2],
                    color='#aab8ca',
                    opacity=0.23,
                    name=f'{hemi.upper()} cortex',
                    hoverinfo='skip',
                    showscale=False
                )
            )

            labels = read_labels_from_annot(
                str(root),
                parc='aparc',
                hemi=hemi,
                verbose=False
            )

            lookup = {
                l.name.replace(f'-{hemi}', '').lower(): l
                for l in labels
            }

            for key, display in ATLAS_NAMES.items():

                lab = lookup.get(key)

                if lab is None:
                    continue

                mask = np.zeros(
                    len(verts),
                    dtype=bool
                )

                mask[lab.vertices] = True

                face_mask = mask[faces].any(axis=1)
                f = faces[face_mask]

                if not len(f):
                    continue

                fig.add_trace(
                    go.Mesh3d(
                        x=verts[:, 0] + shift,
                        y=verts[:, 1],
                        z=verts[:, 2],
                        i=f[:, 0],
                        j=f[:, 1],
                        k=f[:, 2],
                        color=COLOURS[display],
                        opacity=0.96,
                        name=display,
                        legendgroup=display,
                        showlegend=(hemi == 'lh'),
                        hovertemplate=display + '<extra></extra>'
                    )
                )

        fig.update_layout(
            title='3D brain atlas — coloured cortical regions (both hemispheres)',
            scene=dict(
                bgcolor='#0b1729',
                xaxis_visible=False,
                yaxis_visible=False,
                zaxis_visible=False,
                aspectmode='data'
            ),
            legend=dict(font=dict(color='white'))
        )

        return dark(fig, 650), None

    except Exception as e:
        return None, str(e)


# --------------------------------------------------
# SIDEBAR AND UPLOADS
# --------------------------------------------------

st.sidebar.title('🧠 NeuroScan')

page = st.sidebar.radio(
    'Navigate',
    [
        'Overview',
        'Simulation',
        '3D Brain Atlas',
        'Research Findings',
        'Methodology'
    ]
)

st.sidebar.markdown('---')

mri = st.sidebar.file_uploader(
    'MRI image ZIP',
    type=['zip']
)

csvfile = st.sidebar.file_uploader(
    'Dummy participant CSV',
    type=['csv']
)

scans = load_zip(mri) if mri else {}

df = None

if csvfile:
    try:
        df = pd.read_csv(csvfile)
    except Exception as e:
        st.sidebar.error(f'CSV error: {e}')


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.title('🧠 NeuroScan')

st.caption(
    'A research visualisation of published MRI findings '
    'on adolescent e-cigarette use and brain structure'
)

st.markdown('---')


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == 'Overview':

    a, b, c = st.columns(3)

    a.metric('Research measures', '2', 'Surface area + volume')
    b.metric('Research regions', '7', 'Atlas-labelled regions')
    c.metric('3D views', '2', 'Left + right hemispheres')

    st.subheader('Research visualisation platform')

    st.write(
        'Explore participant-linked demo scans, age-matched '
        'reference images, a labelled 3D cortical atlas, and '
        'separate research findings for cortical surface area '
        'and regional volume.'
    )

    st.info(
        'ZIP filenames can include TS001_Axial.png / '
        'TS001_Sagittal.png for participant scans, or '
        '12F_Axial.png / 18M_Sagittal.png for reference scans. '
        'CSV profiles are matched by participant ID.'
    )

    st.warning(
        'Demonstration only: no diagnosis or individual '
        'brain-change prediction. MRI images are displayed '
        'as supplied; no false anatomical overlays are drawn '
        'onto 2D scans.'
    )


# --------------------------------------------------
# PARTICIPANT SIMULATION
# --------------------------------------------------

elif page == 'Simulation':

    st.subheader(
        'Participant-linked six-month demonstration'
    )

    if df is None or df.empty:

        st.warning(
            'Upload the dummy participant CSV in the sidebar '
            'to select a TS profile and use its own simulation period.'
        )

    else:

        idc = get_col(
            df,
            ['Participant ID', 'Participant_ID', 'ID',
             'Participant', 'Code']
        )

        agec = get_col(
            df,
            ['Age', 'Participant Age']
        )

        genderc = get_col(
            df,
            ['Gender', 'Sex']
        )

        periodc = get_col(
            df,
            [
                'Simulation period',
                'Simulation Period (years)',
                'Simulation Period (months)',
                'Simulation Duration',
                'Duration'
            ]
        )

        if not idc:

            st.error(
                'Could not identify the participant ID column. '
                'Expected Participant ID, Participant_ID, ID, '
                'Participant or Code.'
            )

        else:

            ids = (
                df[idc]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            sel = st.selectbox(
                'Select participant',
                ids
            )

            row = df[
                df[idc].astype(str) == sel
            ].iloc[0]

            age = (
                float(row[agec])
                if agec and pd.notna(row[agec])
                else 12.0
            )

            gen = (
                str(row[genderc]).strip().upper()[0]
                if genderc and pd.notna(row[genderc])
                else 'F'
            )

            gen = 'M' if gen == 'M' else 'F'

            st.write('Selected dummy profile')
            st.json(row.to_dict())

            # Read simulation period from the CSV.
            duration = None
            unit = None

            if periodc and pd.notna(row[periodc]):

                duration = float(row[periodc])
                header = str(periodc).lower()

                if 'month' in header:
                    unit = 'months'
                elif 'year' in header:
                    unit = 'years'

            if duration is None or duration <= 0:

                st.error(
                    'A positive simulation period is required in the CSV.'
                )

            elif unit is None:

                st.error(
                    f'The CSV field “{periodc}” needs its unit '
                    '(months or years) in the column name.'
                )

            else:

                total_months = (
                    duration
                    if unit == 'months'
                    else duration * 12
                )

                steps = int(np.ceil(total_months / 6))

                step = st.slider(
                    'Six-month step',
                    0,
                    steps,
                    0
                )

                elapsed = min(step * 6, total_months)

                display_age = age + elapsed / 12

                x, y, z = st.columns(3)

                x.metric('Participant', sel)
                y.metric('CSV starting age', f'{age:g}')
                z.metric(
                    'Selected timeline',
                    f'{elapsed:g} months'
                )

                st.progress(
                    float(elapsed / total_months)
                )

                st.caption(
                    f'Display age: {display_age:.1f} years. '
                    f'Simulation endpoint: {total_months:g} months.'
                )

                # Participant MRI matching
                pid = re.sub(
                    r'[^A-Z0-9]',
                    '',
                    sel.upper()
                )

                st.markdown('### Participant MRI images')

                cols = st.columns(3)

                for col, orient in zip(
                    cols,
                    ['Axial', 'Sagittal', 'Coronal']
                ):

                    img = scans.get(
                        ('participant', pid, orient)
                    )

                    if img is not None:

                        col.image(
                            img,
                            caption=f'{sel} — participant {orient} scan',
                            use_container_width=True
                        )

                    else:

                        ref, key = nearest(
                            scans,
                            display_age,
                            gen,
                            orient
                        )

                        if ref is not None:

                            col.image(
                                ref,
                                caption=(
                                    f'Age-matched reference: '
                                    f'{key[0]}{key[1]} — {orient}; '
                                    'not participant scan'
                                ),
                                use_container_width=True
                            )

                        else:

                            col.info(
                                f'No {orient.lower()} image in ZIP.'
                            )

                # Research results
                st.markdown(
                    '### Research-associated differences — illustrative display'
                )

                st.caption(
                    'The values below are group-level study differences '
                    'supplied in the project notes. They are NOT individual '
                    'rates and are not accumulated every six months as if '
                    'biological change were measured.'
                )

                measure = st.radio(
                    'Measure',
                    [
                        'Regional volume',
                        'Cortical surface area'
                    ],
                    horizontal=True
                )

                vals = VOL if measure == 'Regional volume' else SA

                dd = pd.DataFrame({
                    'Region': list(vals),
                    'Published group difference (%)': [
                        abs(v) for v in vals.values()
                    ]
                })

                fig = px.bar(
                    dd,
                    x='Published group difference (%)',
                    y='Region',
                    orientation='h',
                    color='Region',
                    color_discrete_map=COLOURS,
                    text='Published group difference (%)'
                )

                fig.update_layout(showlegend=False)

                st.plotly_chart(
                    dark(fig),
                    use_container_width=True
                )

                st.info(
                    'The six-month control moves through the '
                    'participant-specific demonstration period and '
                    'updates the age label/reference selection. It does '
                    'not imply a measured six-month decline. A true '
                    'longitudinal change model would need longitudinal '
                    'data and a validated method.'
                )

                if scans:
                    st.success(
                        f'{len(scans)} image(s) loaded from ZIP.'
                    )


# --------------------------------------------------
# 3D BRAIN ATLAS
# --------------------------------------------------

elif page == '3D Brain Atlas':

    st.subheader('Interactive 3D cortical atlas')

    st.write(
        'Rotate, zoom and inspect both hemispheres. Highlighted '
        'regions use anatomical labels from the standard fsaverage '
        'Desikan–Killiany cortical atlas.'
    )

    with st.spinner(
        'Preparing labelled 3D atlas (first run may download atlas files)...'
    ):

        fig, err = make_atlas()

    if fig is not None:

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                'scrollZoom': True,
                'displaylogo': False
            }
        )

    else:

        st.error('3D atlas could not load.')
        st.code('!pip install mne nibabel')
        st.caption(err)

    st.markdown('### Region key')

    for name, col in COLOURS.items():

        st.markdown(
            f'<span style="color:{col};font-size:20px">●</span> '
            f'**{name}**',
            unsafe_allow_html=True
        )

    st.caption(
        'Atlas regions are standard anatomical parcels, '
        'not personalised segmentation of the participant images.'
    )


# --------------------------------------------------
# RESEARCH FINDINGS
# --------------------------------------------------

elif page == 'Research Findings':

    st.subheader(
        'Research findings recorded for this prototype'
    )

    for title, vals, col in [
        ('Cortical surface area', SA, '#4d9cff'),
        ('Regional volume', VOL, '#b28cff')
    ]:

        st.markdown('### ' + title)

        d = pd.DataFrame({
            'Region': list(vals),
            'Difference (%)': list(vals.values())
        })

        f = px.bar(
            d,
            x='Difference (%)',
            y='Region',
            orientation='h',
            text='Difference (%)'
        )

        f.update_traces(
            marker_color=col,
            texttemplate='%{text:.2f}%',
            textposition='outside'
        )

        st.plotly_chart(
            dark(f),
            use_container_width=True
        )

    st.warning(
        'Provisional values from project notes. Check each value '
        'against the original paper before submission. These are '
        'group-level associations, not individual predictions or '
        'six-month rates.'
    )


# --------------------------------------------------
# METHODOLOGY
# --------------------------------------------------

elif page == 'Methodology':

    st.subheader('Methodology and limitations')

    st.markdown('''
- Participant records are selected using the ID column in the uploaded dummy CSV.
- Participant scan files are matched by TS/C ID and view name (for example TS001_Axial.png).
- If an individual view is unavailable, the app displays the closest age/gender reference image and labels it clearly as a reference.
- The six-month timeline uses each selected CSV record’s simulation period. The column heading must specify months or years.
- The 3D model uses the standard fsaverage cortical surface with anatomical Desikan–Killiany labels for the seven named regions.
- The 2D MRI images are not automatically registered to the 3D atlas. Therefore, no coloured ROI marks are drawn on those images; doing so without registration would risk incorrect placement.
- Research percentages are group-level findings and are not treated as an individual biological trajectory.
''')

    st.markdown('### Blood–brain barrier background')

    st.write(
        'The blood–brain barrier is a selective interface that '
        'helps regulate movement of substances from the bloodstream '
        'into the central nervous system. This prototype provides '
        'background context; it does not calculate toxin concentrations '
        'or demonstrate BBB damage.'
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown('---')

st.markdown(
    '<p class="note">NeuroScan | Stripe Young Scientist 2027 | '
    'Educational prototype — not for clinical use.</p>',
    unsafe_allow_html=True
)
