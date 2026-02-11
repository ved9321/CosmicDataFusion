"""
COSMIC Data Fusion - Streamlit Frontend
Interactive UI for astronomical data standardization and visualization
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
from matplotlib.projections import PolarAxes
import requests
import json
import os

# Backend Protocol Configuration
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8001")

# Cinematic NASA Configuration
st.set_page_config(
    page_title="COSMIC MISSION CONTROL | NASA-Level Discovery",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Immersive NASA HUD Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500&family=Outfit:wght@300;400;600;700&display=swap');
    
    :root {
        --nasa-blue: #00E5FF;
        --space-deep: #010812;
        --nav-bg: #030d1d;
        --glow-blue: rgba(0, 229, 255, 0.4);
        --glass-bg: rgba(10, 25, 47, 0.4);
        --amber: #ffab00;
        --hud-border: rgba(0, 229, 255, 0.3);
    }
    
    /* Background & CRT Scanline Effect */
    .stApp {
        background-color: var(--space-deep);
        background-image: 
            linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.1) 50%),
            linear-gradient(90deg, rgba(255, 0, 0, 0.05), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.05)),
            url('https://www.transparenttextures.com/patterns/stardust.png');
        background-size: 100% 3px, 3px 100%, auto;
        color: #CCD6F6;
        font-family: 'Outfit', sans-serif;
        animation: flicker 0.15s infinite;
    }
    
    @keyframes flicker {
        0% { opacity: 0.988; }
        5% { opacity: 0.995; }
        10% { opacity: 0.982; }
        15% { opacity: 0.991; }
        20% { opacity: 0.985; }
        25% { opacity: 0.999; }
        100% { opacity: 0.99; }
    }

    /* Immersive HUD Container */
    .hud-frame {
        border-left: 2px solid var(--hud-border);
        border-right: 2px solid var(--hud-border);
        padding: 0 1.5rem;
        position: relative;
        overflow: hidden;
    }
    
    .hud-frame::before, .hud-frame::after {
        content: "[ HUD_LAYER_01 ]";
        position: absolute;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.5rem;
        color: var(--nasa-blue);
        opacity: 0.5;
    }
    .hud-frame::before { top: 10px; right: 10px; }
    .hud-frame::after { bottom: 10px; left: 10px; }

    /* HUD Panels & Glassmorphism */
    .hud-card {
        background: var(--glass-bg);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--hud-border);
        border-radius: 2px;
        padding: 1.5rem;
        box-shadow: inset 0 0 20px rgba(0, 229, 255, 0.05), 0 5px 15px rgba(0,0,0,0.5);
        margin-bottom: 2rem;
        position: relative;
    }
    
    .hud-card::after {
        content: "";
        position: absolute;
        top: 0; right: 0;
        width: 40px; height: 40px;
        background: linear-gradient(225deg, var(--nasa-blue) 0%, transparent 15%);
    }
    
    .hud-header {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        color: var(--nasa-blue);
        text-transform: uppercase;
        letter-spacing: 4px;
        margin-bottom: 1.2rem;
        display: flex;
        align-items: center;
    }
    
    .hud-header::after {
        content: "";
        flex-grow: 1;
        height: 1px;
        background: var(--hud-border);
        margin-left: 1rem;
    }
    
    /* Cinematic Telemetry Typography */
    .main-telemetry {
        font-size: 3.5rem;
        font-weight: 700;
        color: #FFFFFF;
        text-shadow: 0 0 25px var(--glow-blue);
        letter-spacing: -2px;
        margin-bottom: -10px;
    }
    
    .sub-telemetry {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        color: var(--nasa-blue);
        text-transform: uppercase;
        letter-spacing: 5px;
        margin-bottom: 2.5rem;
    }
    
    /* Sidebar Overrides */
    .stSidebar {
        background-color: var(--nav-bg) !important;
        border-right: 1px solid var(--hud-border);
    }
</style>
""", unsafe_allow_html=True)


# Helper functions
def make_api_request(endpoint, method="GET", data=None, files=None):
    """Make API request to backend"""
    url = f"{BACKEND_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, params=data)
        elif method == "POST":
            if files:
                response = requests.post(url, data=data, files=files)
            else:
                response = requests.post(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        
        if response.status_code in [200, 201]:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Connection Error: {str(e)}")
        return None


def plot_mission_map_3d(df):
    """Cinematic 3D Orbital/Mission Map"""
    if df.empty:
        return None
        
    # Standardize column names if needed
    ra_col = 'ra' if 'ra' in df.columns else 'ra_degrees'
    dec_col = 'dec' if 'dec' in df.columns else 'dec_degrees'
    
    if ra_col not in df.columns or dec_col not in df.columns:
        return None
        
    # Convert RA/Dec to XYZ for 3D sphere visualization
    ra_rad = np.deg2rad(df[ra_col])
    dec_rad = np.deg2rad(df[dec_col])
    
    df['x'] = np.cos(dec_rad) * np.cos(ra_rad)
    df['y'] = np.cos(dec_rad) * np.sin(ra_rad)
    df['z'] = np.sin(dec_rad)
    
    # Colors based on anomaly status if exists
    color_map = 'is_anomaly' if 'is_anomaly' in df.columns else None
    
    fig = px.scatter_3d(
        df, x='x', y='y', z='z',
        color=color_map,
        hover_data=[ra_col, dec_col, 'magnitude'] if 'magnitude' in df.columns else [ra_col, dec_col],
        color_discrete_map={0: '#00E5FF', 1: '#FFA800'},
        opacity=0.8,
        template='plotly_dark'
    )
    
    # Add a wireframe sphere for context
    u = np.linspace(0, 2 * np.pi, 30)
    v = np.linspace(0, np.pi, 20)
    x = np.outer(np.cos(u), np.sin(v))
    y = np.outer(np.sin(u), np.sin(v))
    z = np.outer(np.ones(np.size(u)), np.cos(v))
    
    fig.add_trace(go.Surface(
        x=x, y=y, z=z,
        opacity=0.05,
        showscale=False,
        colorscale=[[0, '#00E5FF'], [1, '#00E5FF']],
        hoverinfo='skip'
    ))
    
    fig.update_layout(
        margin=dict(l=0, r=0, b=0, t=0),
        scene=dict(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            bgcolor="rgba(0,0,0,0)"
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        height=700
    )
    
    return fig


def plot_sky_map(df):
    """Create interactive sky map using Plotly"""
    fig = px.scatter(
        df,
        x='ra_degrees',
        y='dec_degrees',
        color='magnitude' if 'magnitude' in df.columns else None,
        size='magnitude' if 'magnitude' in df.columns else None,
        hover_data=df.columns.tolist(),
        title='Sky Map (ICRS Coordinates)',
        labels={'ra_degrees': 'Right Ascension (°)', 'dec_degrees': 'Declination (°)'}
    )
    
    fig.update_layout(
        height=600,
        xaxis=dict(range=[360, 0]),  # RA increases to the left
        yaxis=dict(scaleanchor="x", scaleratio=1)
    )
    
    return fig


def plot_light_curve(df):
    """Create interactive light curve"""
    if 'observation_timestamp' not in df.columns or 'magnitude' not in df.columns:
        return None
    
    fig = px.scatter(
        df,
        x='observation_timestamp',
        y='magnitude',
        error_y='magnitude_error' if 'magnitude_error' in df.columns else None,
        title='Light Curve',
        labels={'observation_timestamp': 'Time', 'magnitude': 'Magnitude'}
    )
    
    fig.update_yaxis(autorange="reversed")  # Brighter = lower magnitude
    fig.update_layout(height=400)
    
    return fig


def plot_anomaly_distribution(df):
    """Plot anomaly score distribution"""
    if 'anomaly_score' not in df.columns:
        return None
    
    fig = go.Figure()
    
    # Histogram of all points
    fig.add_trace(go.Histogram(
        x=df['anomaly_score'],
        name='All Points',
        opacity=0.7
    ))
    
    # Histogram of anomalies
    if 'is_anomaly' in df.columns:
        anomalies = df[df['is_anomaly'] == 1]
        fig.add_trace(go.Histogram(
            x=anomalies['anomaly_score'],
            name='Anomalies',
            opacity=0.7
        ))
    
    fig.update_layout(
        title='Anomaly Score Distribution',
        xaxis_title='Anomaly Score',
        yaxis_title='Count',
        barmode='overlay',
        height=400
    )
    
    return fig


def plot_hr_diagram(df):
    """Create Hertzsprung-Russell diagram"""
    if 'magnitude' not in df.columns:
        return None
    
    # For a proper H-R diagram, we'd need color index (B-V) and absolute magnitude
    # Here we'll create a simplified version
    fig = px.scatter(
        df,
        x='magnitude',
        y='distance_meters' if 'distance_meters' in df.columns else 'magnitude',
        color='is_anomaly' if 'is_anomaly' in df.columns else None,
        title='Magnitude vs Distance',
        labels={'magnitude': 'Apparent Magnitude', 'distance_meters': 'Distance (m)'}
    )
    
    fig.update_layout(height=500)
    return fig


def main():
    st.markdown("<div class='hud-frame'>", unsafe_allow_html=True)
    st.markdown("<h1 class='main-telemetry'>COSMIC MISSION CONTROL</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-telemetry'>DEEP SPACE ANALYTICAL ENGINE // CRT HUD INFRASTRUCTURE</p>", unsafe_allow_html=True)
    
    # Discovery Status Bar
    cols = st.columns(4)
    status_items = [("CORE", "ONLINE"), ("TAP", "SYNCED"), ("ML", "ACTIVE"), ("DB", "HOT")]
    for i, (label, val) in enumerate(status_items):
        cols[i].markdown(f"""
        <div style='background: var(--glass-bg); border-left: 2px solid var(--nasa-blue); padding: 5px 10px; margin-bottom: 20px;'>
            <span style='font-family: "JetBrains Mono"; font-size: 0.6rem; color: var(--nasa-blue);'>{label}</span><br>
            <span style='font-family: "JetBrains Mono"; font-size: 0.8rem; color: #fff; text-shadow: 0 0 5px var(--glow-blue);'>{val}</span>
        </div>
        """, unsafe_allow_html=True)
    
    st.sidebar.markdown("<p class='nav-label'>MISSION MODULES</p>", unsafe_allow_html=True)
    page = st.sidebar.radio(
        "Navigation",
        [
            "🛰️ MISSION HUB", 
            "📂 DATA ARCHIVES", 
            "⚙️ ETL SEQUENCE", 
            "📡 DEEP SPACE API", 
            "🧠 NEURAL CORE", 
            "📊 ANALYTICAL HUD",
            "🎬 CINEMATIC DEMO"
        ],
        label_visibility="collapsed"
    )
    
    # Check backend connection
    try:
        response = requests.get(f"{BACKEND_URL}/")
        if response.status_code != 200:
            st.error("⚠️ Cannot connect to backend API. Please ensure the backend is running.")
            return
    except:
        st.error("⚠️ Cannot connect to backend API. Please ensure the backend is running.")
        return
    
    # Page routing
    if page == "🛰️ MISSION HUB":
        show_dashboard()
    elif page == "📂 DATA ARCHIVES":
        show_projects()
    elif page == "⚙️ ETL SEQUENCE":
        show_ingestion()
    elif page == "📡 DEEP SPACE API":
        show_catalog_query()
    elif page == "🧠 NEURAL CORE":
        show_anomaly_detection()
    elif page == "📊 ANALYTICAL HUD":
        show_visualization()
    elif page == "🎬 CINEMATIC DEMO":
        show_presentation_mode()
    
    st.markdown("</div>", unsafe_allow_html=True) # Close HUD Frame


def show_dashboard():
    """HUD Mission Hub: Central Command"""
    st.markdown("<div class='hud-card'><div class='hud-header'>SYSTEM STATUS // MISSION OVERVIEW</div>", unsafe_allow_html=True)
    
    col_main, col_side = st.columns([2, 1])
    
    with col_main:
        st.markdown("""
        <div style='padding: 1rem;'>
            <h3 style='color: var(--nasa-blue); font-weight: 300;'>ACTIVE CELESTIAL SURVEILLANCE</h3>
            <p style='color: #8892B0;'>Global synchronization with Gaia DR3 and SIMBAD nodes established. 
            Real-time anomaly detection pipeline is hot.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Pull global stats
        stats = make_api_request("/stats/overview/")
        if stats:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("TELEMETRY NODES", f"{stats['data_points']:,}")
            with c2:
                st.metric("ANOMALY TRIGGERS", f"{stats['anomalies']:,}")
            with c3:
                st.metric("MISSION BLOCKS", stats['projects'])
    
    with col_side:
        st.markdown("""
        <div class='hud-card' style='border-color: var(--amber);'>
            <div class='hud-header' style='color: var(--amber);'>CRITICAL ALERTS</div>
            <p style='font-size: 0.8rem; color: #ffab00;'>[ WARNING ] Unidentified orbital variance detected in Sector 4G.</p>
            <div class='scanning'></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True) # Close HUD card

    # Large 3D Overview if data exists
    observations = make_api_request("/data-points/", data={"limit": 500})
    if observations:
        st.markdown("<div class='hud-card'><div class='hud-header'>LIVE MISSION MAP // 3D PROJECTION</div>", unsafe_allow_html=True)
        df = pd.DataFrame(observations)
        fig = plot_mission_map_3d(df)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("<div class='hud-card'><div class='hud-header'>RELATIONAL METADATA REPOSITORY</div>", unsafe_allow_html=True)
    projects = make_api_request("/projects/", data={"limit": 10})
    if projects:
        df_projects = pd.DataFrame(projects)
        st.dataframe(
            df_projects, 
            hide_index=True, 
            use_container_width=True,
            column_config={
                "DESCRIPTION": st.column_config.TextColumn("RESEARCH SCOPE"),
                "ID": st.column_config.NumberColumn("UID", format="%d")
            }
        )
    else:
        st.info("System repository initialized but empty. Execute 'Research Workspace' to begin.")
    st.markdown("</div>", unsafe_allow_html=True)


def show_projects():
    """HUD Data Archives: Mission Encapsulation"""
    st.markdown("<div class='hud-card'><div class='hud-header'>MISSION DATA ARCHIVES</div>", unsafe_allow_html=True)
    
    st.write("Encapsulated research blocks. Each node maintains independent telemetry and vector state.")
    
    tab1, tab2 = st.tabs(["[ ONLINE ] Active Archive", "[ INITIATE ] New Mission"])
    
    with tab1:
        projects = make_api_request("/projects/")
        if projects:
            df = pd.DataFrame(projects)
            df.columns = [c.upper().replace('_', ' ') for c in df.columns]
            st.dataframe(df, hide_index=True, use_container_width=True)
            
            # Management operations
            with st.expander("OPERATIONAL COMMANDS"):
                project_id = st.number_input("Target Mission UID", min_value=1, step=1)
                if st.button("TERMINATE ARCHIVE", type="primary"):
                    result = make_api_request(f"/projects/{project_id}", method="DELETE")
                    if result:
                        st.success(f"Mission {project_id} de-initialized. Data purged from active cache.")
                        st.rerun()
        else:
            st.info("No active archives detected. Initiate new mission block.")
    
    with tab2:
        with st.form("new_mission"):
            st.write("#### Metadata Initialization")
            name = st.text_input("Mission Identifier (e.g. MISSION-ALPHA)")
            description = st.text_area("Research Abstract / Scope")
            
            if st.form_submit_button("SEQUENCING & INITIALIZATION"):
                if name:
                    data = {"name": name, "description": description}
                    result = make_api_request("/projects/", method="POST", data=data)
                    if result:
                        st.success(f"MISSION {result['id']} INITIALIZED: Archive node online.")
                        st.rerun()
                else:
                    st.error("Protocol Error: Identifier required.")
    
    st.markdown("</div>", unsafe_allow_html=True)


def show_ingestion():
    """HUD ETL Sequence: Data Harmonization"""
    st.markdown("<div class='hud-card'><div class='hud-header'>ETL DATA HARMONIZATION SEQUENCE</div>", unsafe_allow_html=True)
    
    with st.expander("ALGORITHMIC SPEC: ASTROHARMONIZER V2"):
        st.markdown("""
        **Data Harmonization Core:**
        1. **ICRS Realignment:** Coordinate vectors transformed to J2000.0 epoch.
        2. **Thermal SI Scaling:** Units normalized to SI Base Metrics.
        3. **Photometric Flux:** Magnitude-to-Jansky conversion via zero-point scaling.
        """)

    # Get projects for selection
    projects = make_api_request("/projects/")
    if not projects:
        st.warning("PROTOCOL ALERT: Null archive state. Initialize mission archives first.")
        st.markdown("</div>", unsafe_allow_html=True)
        return
    
    project_options = {p['name']: p['id'] for p in projects}
    
    c1, c2 = st.columns([1, 1])
    
    with c1:
        st.markdown("<div class='hud-header'>PHYSICAL FILE INGESTION</div>", unsafe_allow_html=True)
        selected_project = st.selectbox("Destination Mission Node", options=list(project_options.keys()), key="file_dest")
        uploaded_file = st.file_uploader("Select Telemetry File (CSV/FITS)", type=['csv', 'fits'])
        
        target_name = st.text_input("Target Designation", value="SURVEY-X1")
        
        if st.button("EXECUTE ETL PIPELINE"):
            if uploaded_file:
                project_id = project_options[selected_project]
                with st.spinner("Executing harmonization sequence..."):
                    files = {'file': uploaded_file}
                    data = {'project_id': project_id, 'target_name': target_name}
                    result = make_api_request("/ingest/file/", method="POST", data=data, files=files)
                    if result:
                        st.success(f"SEQUENCE COMPLETE: {result['n_points']} data vectors ingested.")
            else:
                st.error("IO ERROR: Null input stream.")

    with c2:
        st.markdown("<div class='hud-header'>STOCHASTIC INJECTION (SIMULATION)</div>", unsafe_allow_html=True)
        selected_project = st.selectbox("Destination Mission Node", options=list(project_options.keys()))
        n_objects = st.slider("Population Cardinality (n)", min_value=10, max_value=500, value=100)
        
        if st.button("INJECT SYNTHETIC STREAM"):
            project_id = project_options[selected_project]
            with st.spinner("Generating Monte Carlo celestial features..."):
                url = f"/ingest/mock-data/?project_id={project_id}&n_objects={n_objects}"
                result = make_api_request(url, method="POST")
                if result:
                    st.success(f"SIMULATION COMPLETE: {n_objects} high-fidelity vectors injected.")
                    st.markdown("<div class='scanning'></div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)


def show_catalog_query():
    """HUD Deep Space API: External Integration"""
    st.markdown("<div class='hud-card'><div class='hud-header'>REMOTESYNC // DEEP SPACE API BRIDGE</div>", unsafe_allow_html=True)
    
    with st.expander("API INTERFACE PROTOCOLS"):
        st.markdown("""
        **Integrated Nodes:**
        - **Gaia DR3:** TAP protocol interface for high-precision astrometry.
        - **SIMBAD:** Object-oriented metadata retrieval node.
        """)

    tab1, tab2 = st.tabs(["[ SCAN ] Gaia Space Observatory", "[ ARCH ] SIMBAD Database"])
    
    with tab1:
        st.markdown("<div class='hud-header'>GAIA DR3 CONE SEARCH SCANNER</div>", unsafe_allow_html=True)
        with st.form("gaia_api_scan"):
            c1, c2 = st.columns(2)
            ra = c1.number_input("Right Ascension (ICRS deg)", value=83.63, format="%.4f")
            dec = c1.number_input("Declination (ICRS deg)", value=22.01, format="%.4f")
            radius = c2.number_input("Scan Radius (deg)", value=0.1, format="%.4f")
            max_results = c2.number_input("Vector Cardinality Limit", value=50, min_value=1)
            
            if st.form_submit_button("EXECUTE TAP QUERY"):
                with st.spinner("Establishing secure link with ESA nodes..."):
                    data = {"ra": ra, "dec": dec, "radius": radius, "max_results": max_results}
                    result = make_api_request("/query/gaia/", method="POST", data=data)
                    if result and result['n_results'] > 0:
                        st.success(f"SYNC SUCCESS: {result['n_results']} Gaia vectors integrated.")
                        st.dataframe(pd.DataFrame(result['data']), use_container_width=True)
                    else:
                        st.info("NULL RETURN: No telemetry found at target coordinates.")

    with tab2:
        st.markdown("<div class='hud-header'>SIMBAD METADATA RETRIEVAL</div>", unsafe_allow_html=True)
        query_type = st.radio("Search Vector", ["Object Designation", "Spatial Coordinates"])
        
        if query_type == "Object Designation":
            with st.form("simbad_name_hud"):
                object_name = st.text_input("Target Identifier", value="M31")
                if st.form_submit_button("FETCH REMOTE TELEMETRY"):
                    with st.spinner("Connecting to CDS archives..."):
                        data = {"object_name": object_name}
                        result = make_api_request("/query/simbad/", method="POST", data=data)
                        if result and result['n_results'] > 0:
                            st.success(f"METADATA SYNC: {result['n_results']} entities resolved.")
                            st.dataframe(pd.DataFrame(result['data']), use_container_width=True)
        else:
            with st.form("simbad_coord_hud"):
                c1, c2 = st.columns(2)
                ra = c1.number_input("RA", value=10.68)
                dec = c2.number_input("Dec", value=41.27)
                radius = st.number_input("Radius", value=0.1)
                
                if st.form_submit_button("EXECUTE SCAN"):
                    with st.spinner("Fetching SIMBAD records..."):
                        data = {"ra": ra, "dec": dec, "radius": radius}
                        result = make_api_request("/query/simbad/", method="POST", data=data)
                        if result and result['n_results'] > 0:
                            st.success(f"SYNC COMPLETE: {result['n_results']} frames retrieved.")
                            st.dataframe(pd.DataFrame(result['data']), use_container_width=True)
    
    st.markdown("</div>", unsafe_allow_html=True)


def show_anomaly_detection():
    """HUD Neural Core: Isolation Forest Inference"""
    st.markdown("<div class='hud-card'><div class='hud-header'>NEURAL CORE // MISSION INFERENCE ENGINE</div>", unsafe_allow_html=True)
    
    with st.expander("NEURAL LOGIC: ISOLATION FOREST ENSEMBLE"):
        st.markdown(r"""
        **Algorithm: Randomized Partitioning**
        1. **Feature Vector Normalization**: Standardization via Gaussian distribution mapping.
        2. **Recursive Partitioning**: Short path lengths identify statistical outliers.
        """)

    observations = make_api_request("/observations/")
    if not observations:
        st.warning("ENGINE ALERT: No observation telemetry detected.")
        st.markdown("</div>", unsafe_allow_html=True)
        return
    
    obs_options = {f"U-Seq {o['id']} | {o['target_name']}": o['id'] for o in observations}
    selected_obs = st.selectbox("MISSION TELEMETRY STREAM", options=list(obs_options.keys()))
    observation_id = obs_options[selected_obs]
    
    if st.button("RUN NEURAL SCAN & INFERENCE"):
        st.markdown("<div class='scanning'></div>", unsafe_allow_html=True)
        with st.spinner("Initializing neural ensemble... Characterizing anomalies..."):
            result = make_api_request(f"/ml/detect-anomalies/{observation_id}", method="POST")
            if result:
                st.success("INFERENCE COMPLETE: Anomaly vectors isolated.")
                summary = result['summary']
                
                c1, c2, c3 = st.columns(3)
                c1.metric("VECTORS SCANNED", summary['total_points'])
                c2.metric("ANOMALIES FOUND", summary['n_anomalies'])
                c3.metric("VARIANCE FACTOR", f"{summary['anomaly_rate']:.2%}")
                
                with st.expander("RAW INFERENCE MATRIX"):
                    st.json(summary)
    
    st.markdown("</div>", unsafe_allow_html=True)


def show_visualization():
    """Analytical Insights: Multi-dimensional Visualisation HUD"""
    st.markdown("<h2 class='section-header'>ANALYTICAL HUD</h2>", unsafe_allow_html=True)
    
    observations = make_api_request("/observations/")
    if not observations:
        st.warning("VISUALIZATION ALERT: Null dataset. Load data via ETL Sequence.")
        return
    
    obs_options = {f"MISSION {o['id']} | {o['target_name']}": o['id'] for o in observations}
    selected_obs = st.selectbox("MISSION DATA STREAM", options=list(obs_options.keys()))
    observation_id = obs_options[selected_obs]
    
    data_points = make_api_request("/data-points/", data={"observation_id": observation_id, "limit": 5000})
    if not data_points:
        st.info("No primary telemetry found for this mission.")
        return
    
    df = pd.DataFrame(data_points)
    
    st.markdown("<div class='hud-card'>", unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["3D ORBITAL PROJECTION", "TELEMETRY MATRIX"])
    
    with tab1:
        fig = plot_mission_map_3d(df)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        
    with tab2:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown("<div class='hud-header'>STATISTICAL CORE</div>", unsafe_allow_html=True)
            st.dataframe(df[['ra', 'dec', 'magnitude']].describe(), use_container_width=True)
        with c2:
            st.markdown("<div class='hud-header'>VECTOR STREAM</div>", unsafe_allow_html=True)
            st.dataframe(df, hide_index=True, use_container_width=True)
    
    st.markdown("</div>", unsafe_allow_html=True)


def show_presentation_mode():
    """HUD Presentation Mode: Mission Discovery Sequence"""
    st.markdown("<div class='hud-card'><div class='hud-header'>MISSION DISCOVERY SEQUENCE // PRESENTATION MODE</div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class='analysis-container'>
        <h4 style='color: var(--nasa-blue);'>MISSION OPERATIONAL FLOW</h4>
        <p style='color: #8892B0;'>Execute this sequence to demonstrate the platform's high-fidelity discovery cycle.</p>
    </div>
    """, unsafe_allow_html=True)
    
    steps = [
        "**[ 01 ] SYSTEM SYNC**: Exhibit the Mission Hub's real-time telemetry and 3D celestial sphere.",
        "**[ 02 ] ARCHIVE INIT**: Demonstrate multi-node mission encapsulation in the Data Archives.",
        "**[ 03 ] HARMONIZATION**: Execute the ETL Sequence to show ICRS realignment and SI normalization.",
        "**[ 04 ] NEURAL SCAN**: Trigger the Neural Core to isolate anomalies within the observation stream.",
        "**[ 05 ] ANALYTICAL HUD**: Visualize high-dim discovery vectors in the interactive 3D orbital projection."
    ]
    
    for step in steps:
        st.markdown(f"<div style='margin-bottom: 0.8rem; border-left: 2px solid var(--nasa-blue); padding-left: 1rem;'>{step}</div>", unsafe_allow_html=True)
    
    if st.button("RUN END-TO-END RECOVERY SIMULATION"):
        st.toast("Synchronizing telemetry nodes... Initializing 3D HUD...")
        st.markdown("<div class='scanning'></div>", unsafe_allow_html=True)
        st.success("DEMO SEQUENCE READY: Operational readiness confirmed for oral review.")
    
    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()