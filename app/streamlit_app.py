"""
Main Streamlit application for Ersilia Analytics Dashboard.
"""
import streamlit as st
import os
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

# Afegir el directori pare al path per importar utils
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import app modules
from components.ui_helpers import apply_custom_css, display_sidebar_logo, show_data_status
from cache_utils import (
    load_airtable_data_cached, load_repos_data_cached,
    process_date_columns_cached, calculate_repo_timeline_cached,
    calculate_contributor_stats_cached, calculate_community_metrics_cached
)
from sections import (
    show_overview, show_project_lifecycle, show_publications,
    show_repositories, show_community, show_data_summary
)

# ============================================
# PAGE CONFIGURATION
# ============================================

st.set_page_config(
    page_title="Ersilia Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_css()

st.markdown('<h1 class="main-header">📊 Ersilia Analytics Dashboard</h1>', unsafe_allow_html=True)


# ============================================
# SESSION STATE INITIALIZATION
# ============================================

if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False


# ============================================
# SIDEBAR
# ============================================

with st.sidebar:
    display_sidebar_logo()
    st.title("Navigation")
    
    # Data loading section
    st.header("📂 Data Configuration")
    
    airtable_path = st.text_input(
        "Airtable Data Path",
        value="/home/hmayans/Documents/ersilia-stats/data/new",
        help="Path to the directory containing Airtable data"
    )
    
    default_token = os.getenv('GITHUB_TOKEN', '')
    github_token = st.text_input(
        "GitHub Token (optional)",
        type="password",
        value=default_token,
        help="GitHub personal access token for repository data enrichment"
    )
    
    if st.button("📥 Load Data"):
        with st.spinner("Loading data..."):
            try:
                # Load Airtable data
                airtable_data = load_airtable_data_cached(airtable_path)
                
                # Process dates
                st.session_state.df_projects = process_date_columns_cached(airtable_data['projects'], 'projects')
                st.session_state.df_community = process_date_columns_cached(airtable_data['community'], 'community')
                
                # Other tables
                st.session_state.df_pubs = airtable_data['publications']
                st.session_state.df_orgs = airtable_data['organisations']
                st.session_state.df_conferences = airtable_data['conferences']
                st.session_state.df_events = airtable_data['events']
                st.session_state.df_blogposts = airtable_data['blogposts']
                st.session_state.df_countries = airtable_data['countries']
                
                # Load repositories
                current_dir = os.getcwd()
                csv_filename = os.path.join(os.path.dirname(os.path.dirname(current_dir)), 'scripts', 'eda', 'repos_gitAPI.csv')
                
                st.session_state.df_repos = load_repos_data_cached(
                    csv_filename, 
                    github_token, 
                    airtable_data.get('repositories', pd.DataFrame())
                )
                
                # Calculate cached metrics
                st.session_state.repo_timeline = calculate_repo_timeline_cached(st.session_state.df_repos)
                st.session_state.contributor_stats = calculate_contributor_stats_cached(st.session_state.df_repos)
                st.session_state.community_metrics = calculate_community_metrics_cached(st.session_state.df_community)
                
                st.session_state.data_loaded = True
                st.success("✅ Data loaded successfully!")
                
            except Exception as e:
                st.error(f"Error loading data: {str(e)}")
                import traceback
                st.error(traceback.format_exc())
    
    st.divider()
    
    # Navigation
    st.header("📊 Analysis Sections")
    analysis_section = st.radio(
        "Select Analysis",
        [
            "🏠 Overview",
            "📈 Project Lifecycle",
            "📊 Publication Impact",
            "📁 Repository Analysis",
            "👥 Community Analysis",
            "📋 Data Summary"
        ]
    )
    
    # Data status
    if st.session_state.data_loaded:
        show_data_status(
            st.session_state.data_loaded,
            st.session_state.df_projects,
            st.session_state.df_pubs,
            st.session_state.df_repos,
            st.session_state.df_community
        )
        
        if st.button("🗑️ Clear Cache"):
            st.cache_data.clear()
            st.cache_resource.clear()
            st.success("Cache cleared!")
    else:
        show_data_status(False, None, None, None, None)


# ============================================
# MAIN CONTENT
# ============================================

if not st.session_state.data_loaded:
    st.info("👈 Please load data from the sidebar to begin analysis")
    st.stop()

# Get data from session state
df_projects = st.session_state.df_projects
df_pubs = st.session_state.df_pubs
df_community = st.session_state.df_community
df_repos = st.session_state.df_repos
df_orgs = st.session_state.df_orgs
df_conferences = st.session_state.df_conferences
df_events = st.session_state.df_events
df_blogposts = st.session_state.df_blogposts
df_countries = st.session_state.df_countries

repo_timeline = st.session_state.repo_timeline
contributor_stats = st.session_state.contributor_stats
community_metrics = st.session_state.community_metrics

# Show selected section
if analysis_section == "🏠 Overview":
    show_overview(df_projects, df_pubs, df_repos)

elif analysis_section == "📈 Project Lifecycle":
    show_project_lifecycle(df_projects)

elif analysis_section == "📊 Publication Impact":
    show_publications(df_pubs)

elif analysis_section == "👥 Community Analysis":
    show_community(df_community, community_metrics)

elif analysis_section == "📋 Data Summary":
    show_data_summary(
        df_projects, df_pubs, df_repos, df_community,
        df_orgs, df_conferences, df_events, df_blogposts, df_countries
    )
elif analysis_section == "📁 Repository Analysis":
    show_repositories(df_repos, repo_timeline, contributor_stats, df_projects)
# Footer
st.divider()
st.caption("Ersilia Analytics Dashboard | Built with Streamlit | Cache enabled for better performance")