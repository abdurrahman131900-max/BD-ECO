import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Configure Streamlit page
st.set_page_config(
    page_title="Bangladesh Development & Economic Dashboard",
    page_icon="🇧🇩",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling for a polished modern UI
st.markdown("""
<style>
    .main-title {
        font-size: 2.6rem;
        font-weight: 800;
        color: #006a4e; /* Bangladesh Green */
        margin-bottom: 0.2rem;
    }
    .subtitle {
        font-size: 1.1rem;
        color: #555;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border-left: 5px solid #f42a41; /* Bangladesh Red */
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-title">Bangladesh Development & Economic Indicators Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">An interactive tool to explore historical metrics, growth parameters, and social indicators.</div>', unsafe_allow_html=True)

@st.cache_data
def load_data():
    # Fallback to absolute or relative file paths
    try:
        df = pd.read_csv("bangladesh_economic_dataset_cleaned.csv")
    except Exception:
        df = pd.read_csv("/content/drive/MyDrive/Financial crisis/bangladesh_economic_dataset_cleaned.csv")
    return df

df = load_data()

# Sidebar Filters
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/f/f9/Flag_of_Bangladesh.svg", width=120)
st.sidebar.title("Dashboard Controls")

year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=int(df['year'].min()),
    max_value=int(df['year'].max()),
    value=(int(df['year'].min()), int(df['year'].max()))
)

# Filter dynamic dataset
filtered_df = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]

# Define numeric columns for visualization selection
numeric_cols = filtered_df.select_dtypes(include=[np.number]).columns.tolist()
if 'year' in numeric_cols:
    numeric_cols.remove('year')

# Tabs Layout
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Overview Metrics", 
    "⏳ Historical Trends", 
    "🔄 Relationship Plots", 
    "📋 Dataset Explorer"
])

# Tab 1: Overview
with tab1:
    st.subheader("Key Indicators Snapshot")
    latest_year = filtered_df['year'].max()
    latest_data = filtered_df[filtered_df['year'] == latest_year].iloc[0]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""<div class='metric-card'>
            <h3>Selected Year</h3>
            <h2>{latest_year}</h2>
        </div>""", unsafe_allow_html=True)
    with col2:
        lit_val = latest_data.get('literacy_rate_percent', 'N/A')
        st.markdown(f"""<div class='metric-card'>
            <h3>Literacy Rate</h3>
            <h2>{lit_val}%</h2>
        </div>""", unsafe_allow_html=True)
    with col3:
        gni_val = latest_data.get('gni_billion_usd', 'N/A')
        st.markdown(f"""<div class='metric-card'>
            <h3>GNI (Billion USD)</h3>
            <h2>${gni_val} B</h2>
        </div>""", unsafe_allow_html=True)
    
    st.write("")
    st.markdown("### Key Indicators Performance Trend")
    default_indicators = [c for c in ['literacy_rate_percent', 'gni_billion_usd', 'death_rate'] if c in numeric_cols]
    if default_indicators:
        fig_overview = px.line(
            filtered_df, 
            x='year', 
            y=default_indicators,
            title="Growth and Social Trajectories",
            markers=True,
            template="plotly_white"
        )
        st.plotly_chart(fig_overview, use_container_width=True)

# Tab 2: Trends
with tab2:
    st.subheader("Dynamic Trend Plotter")
    selected_indicator = st.selectbox("Select Indicator to Visualize:", numeric_cols, index=0)
    if selected_indicator:
        fig_trend = px.line(
            filtered_df,
            x='year',
            y=selected_indicator,
            title=f"{selected_indicator.replace('_', ' ').title()} Progression",
            markers=True,
            template="plotly_white"
        )
        st.plotly_chart(fig_trend, use_container_width=True)

# Tab 3: Relationships
with tab3:
    st.subheader("Two-Variable Correlations & Scatter Analysis")
    col_x, col_y = st.columns(2)
    with col_x:
        x_var = st.selectbox("Select X-axis:", numeric_cols, index=0)
    with col_y:
        y_var = st.selectbox("Select Y-axis:", numeric_cols, index=min(1, len(numeric_cols)-1))
        
    fig_scatter = px.scatter(
        filtered_df,
        x=x_var,
        y=y_var,
        trendline="ols",
        color="year",
        title=f"{y_var.replace('_', ' ').title()} vs {x_var.replace('_', ' ').title()}",
        template="plotly_white"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# Tab 4: Raw Data
with tab4:
    st.subheader("Export & View Filtered Data")
    st.dataframe(filtered_df)
