"""
UI helpers for Streamlit app.
"""
import streamlit as st


def apply_custom_css():
    """Apply custom CSS styling"""
    st.markdown("""
    <style>
        .main-header {
            font-size: 2.5rem;
            color: #2E86AB;
            text-align: center;
            margin-bottom: 2rem;
        }
        .sub-header {
            font-size: 1.8rem;
            color: #A23B72;
            margin-top: 2rem;
            margin-bottom: 1rem;
        }
        .metric-card {
            background-color: #f8f9fa;
            padding: 1rem;
            border-radius: 10px;
            border-left: 5px solid #2E86AB;
            margin-bottom: 1rem;
        }
        .stButton>button {
            width: 100%;
            background-color: #2E86AB;
            color: white;
        }
        .download-section {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 10px;
            margin: 1rem 0;
        }
    </style>
    """, unsafe_allow_html=True)


def display_sidebar_logo():
    """Display logo in sidebar"""
    st.sidebar.image(
        "https://github.com/ersilia-os/ersilia/blob/master/assets/Ersilia_Plum.png?raw=true", 
        width=200
    )


def show_data_status(data_loaded, df_projects, df_pubs, df_repos, df_community):
    """Show data loading status in sidebar"""
    st.sidebar.divider()
    
    if data_loaded:
        st.sidebar.success("✅ Data Loaded")
        st.sidebar.caption(f"Projects: {len(df_projects)}")
        st.sidebar.caption(f"Publications: {len(df_pubs)}")
        st.sidebar.caption(f"Repositories: {len(df_repos)}")
        st.sidebar.caption(f"Community: {len(df_community)}")
        
        if 'start_date' in df_repos.columns:
            st.sidebar.caption(f"📅 Has creation dates: Yes")
        else:
            st.sidebar.caption(f"📅 Has creation dates: No")
    else:
        st.sidebar.warning("📁 Data not loaded")
        st.sidebar.info("Click 'Load Data' button to begin")