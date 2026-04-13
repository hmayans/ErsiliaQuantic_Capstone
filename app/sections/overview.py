"""
Overview section of the Streamlit app.
"""
import streamlit as st
from components.metrics import display_overview_metrics
from components.download_buttons import create_overview_summary, download_csv_button, download_text_button


def show(df_projects, df_pubs, df_repos):
    """Display overview section"""
    st.markdown('<h2 class="sub-header">Dashboard Overview</h2>', unsafe_allow_html=True)
    
    # Display metrics
    display_overview_metrics(df_projects, df_pubs, df_repos)
    
    # Quick insights
    st.markdown("### 🚀 Quick Insights")
    
    insight_col1, insight_col2, insight_col3 = st.columns(3)
    
    with insight_col1:
        with st.container(border=True):
            st.subheader("📅 Recent Projects")
            if 'start_date' in df_projects.columns:
                recent_projects = df_projects.sort_values('start_date', ascending=False).head(3)
                for idx, row in recent_projects.iterrows():
                    st.write(f"• **{row['name']}** - {row['status']}")
    
    with insight_col2:
        with st.container(border=True):
            st.subheader("🏆 Top Publications")
            if 'citations' in df_pubs.columns:
                top_pubs = df_pubs.sort_values('citations', ascending=False).head(3)
                for idx, row in top_pubs.iterrows():
                    title = row['title'][:40] + "..." if len(row['title']) > 40 else row['title']
                    st.write(f"• **{title}** - {row['citations']} citations")
    
    with insight_col3:
        with st.container(border=True):
            st.subheader("⭐ Top Repositories")
            if 'stars' in df_repos.columns:
                top_repos = df_repos.sort_values('stars', ascending=False).head(3)
                for idx, row in top_repos.iterrows():
                    st.write(f"• **{row['name']}** - {row['stars']} ⭐")
    
    # Download section
    with st.expander("📥 Download Overview Data"):
        col1, col2 = st.columns(2)
        summary_df, markdown_summary = create_overview_summary(df_projects, df_pubs, df_repos)
        
        with col1:
            download_csv_button(summary_df, "ersilia_overview_summary.csv", "📥 Download Summary as CSV")
        
        with col2:
            download_text_button(markdown_summary, "ersilia_overview_summary.txt", "📥 Download Summary as TXT")
    
        # Show all projects ordered by most recent start_date
        st.markdown("### 🗂️ All Projects (Most Recent First)")
        if 'start_date' in df_projects.columns:
            all_projects = df_projects.sort_values('start_date', ascending=False)
            st.dataframe(
                all_projects[['name', 'status', 'start_date', 'end_date']]
                if set(['name', 'status', 'start_date', 'end_date']).issubset(all_projects.columns)
                else all_projects
            )
        else:
            st.info("No project start dates available.")