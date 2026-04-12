"""
Reusable download button components.
"""
import streamlit as st
import pandas as pd
from datetime import datetime


def download_csv_button(data, filename, label, key=None):
    """Create a CSV download button"""
    if isinstance(data, pd.DataFrame):
        csv = data.to_csv(index=False)
    else:
        # Assume it's a string or bytes
        csv = data
    
    st.download_button(
        label=label,
        data=csv,
        file_name=filename,
        mime="text/csv",
        key=key
    )


def download_html_button(fig, filename, label, key=None):
    """Create an HTML download button for Plotly figures"""
    html = fig.to_html()
    st.download_button(
        label=label,
        data=html,
        file_name=filename,
        mime="text/html",
        key=key
    )


def download_text_button(text, filename, label, key=None):
    """Create a text file download button"""
    st.download_button(
        label=label,
        data=text,
        file_name=filename,
        mime="text/plain",
        key=key
    )


def create_overview_summary(df_projects, df_pubs, df_repos):
    """Create overview summary dataframes and text"""
    completed_projects = len(df_projects[df_projects['status'] == 'Done'])
    completion_rate = (completed_projects / len(df_projects)) * 100 if len(df_projects) > 0 else 0
    avg_duration = df_projects['duration_days'].mean() if 'duration_days' in df_projects.columns else 0
    
    # Summary dataframe
    summary_data = {
        'Metric': ['Total Projects', 'Active Projects', 'Completed Projects', 
                  'Completion Rate', 'Avg Duration (days)', 'Total Publications',
                  'Total Citations', 'Total Repositories', 'Total Stars'],
        'Value': [
            len(df_projects),
            len(df_projects[df_projects['status'] == 'In progress']),
            completed_projects,
            f"{completion_rate:.1f}%",
            f"{avg_duration:.1f}" if not pd.isna(avg_duration) else "N/A",
            len(df_pubs),
            df_pubs['citations'].sum() if 'citations' in df_pubs.columns else 0,
            len(df_repos),
            df_repos['stars'].sum() if 'stars' in df_repos.columns else 0
        ]
    }
    summary_df = pd.DataFrame(summary_data)
    
    # Markdown summary
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    markdown_summary = f"""
    # Ersilia Dashboard Overview
    Generated: {timestamp}
    
    ## Key Metrics
    - **Total Projects:** {len(df_projects)}
    - **Active Projects:** {len(df_projects[df_projects['status'] == 'In progress'])}
    - **Completed Projects:** {completed_projects}
    - **Completion Rate:** {completion_rate:.1f}%
    - **Avg Project Duration:** {avg_duration:.1f} days
    
    - **Total Publications:** {len(df_pubs)}
    - **Total Citations:** {df_pubs['citations'].sum() if 'citations' in df_pubs.columns else 0}
    
    - **Total Repositories:** {len(df_repos)}
    - **Total Stars:** {df_repos['stars'].sum() if 'stars' in df_repos.columns else 0}
    - **Total Forks:** {df_repos['forks'].sum() if 'forks' in df_repos.columns else 0}
    """
    
    return summary_df, markdown_summary