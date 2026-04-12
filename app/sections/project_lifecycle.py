"""
Project Lifecycle section of the Streamlit app.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from components.metrics import display_project_metrics
from components.download_buttons import download_csv_button, download_html_button
from cache_utils import create_timeline_figure_cached  


def show(df_projects):
    """Display project lifecycle section"""
    st.markdown('<h2 class="sub-header">Project Lifecycle Analysis</h2>', unsafe_allow_html=True)
    
    # Project metrics
    display_project_metrics(df_projects)
    
    # Project timeline
    st.markdown("### 📊 Project Timeline")
    
    df_projects_sorted = df_projects.sort_values('start_date', ascending=True)
    
    color_map = {
        'Done': "#58b358",
        'In progress': "#5b74aa",
        'Stuck': "#a84848"
    }
    
    today_date = pd.to_datetime('today').normalize()
    
    fig = create_timeline_figure_cached(df_projects_sorted, color_map, today_date)
    st.plotly_chart(fig, use_container_width=True)
    
    # Status distribution and data table
    col1, col2 = st.columns(2)
    
    with col1:
        status_fig = px.pie(
            df_projects,
            names='status',
            title='Project Status Distribution',
            color='status',
            color_discrete_map=color_map
        )
        st.plotly_chart(status_fig, use_container_width=True)
    
    with col2:
        st.dataframe(
            df_projects[['name', 'status', 'start_date', 'end_date', 'duration_days']]
            .sort_values('start_date', ascending=False),
            use_container_width=True,
            height=400
        )
    
    # Download section
    st.markdown("---")
    with st.expander("📥 Download Project Data"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            download_html_button(fig, "ersilia_project_timeline.html", "📥 Download Timeline Chart")
        
        with col2:
            download_html_button(status_fig, "ersilia_project_status.html", "📥 Download Status Chart")
        
        with col3:
            csv_data = df_projects[['name', 'status', 'start_date', 'end_date', 'duration_days']].to_csv(index=False)
            download_csv_button(csv_data, "ersilia_projects.csv", "📥 Download Project Data")