"""
Data Summary section of the Streamlit app.
"""
import streamlit as st
import pandas as pd
from components.download_buttons import download_csv_button


def show(df_projects, df_pubs, df_repos, df_community, df_orgs, df_conferences, df_events, df_blogposts, df_countries):
    """Display data summary section"""
    st.markdown('<h2 class="sub-header">Data Summary</h2>', unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Projects", "Publications", "Repositories", "Community", "All Tables"
    ])
    
    with tab1:
        _show_table_summary(df_projects, "Projects")
    
    with tab2:
        _show_table_summary(df_pubs, "Publications")
    
    with tab3:
        _show_table_summary(df_repos, "Repositories")
    
    with tab4:
        _show_table_summary(df_community, "Community")
    
    with tab5:
        _show_all_tables({
            "Projects": df_projects,
            "Publications": df_pubs,
            "Repositories": df_repos,
            "Community": df_community,
            "Organisations": df_orgs,
            "Conferences": df_conferences,
            "Events": df_events,
            "Blog Posts": df_blogposts,
            "Countries": df_countries
        })


def _show_table_summary(df, name):
    """Show summary for a single table"""
    st.subheader(f"{name} Data")
    st.dataframe(df, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Column Information:**")
        st.write(df.dtypes)
    with col2:
        st.write("**Missing Values:**")
        missing_values = df.isnull().sum()
        st.write(missing_values[missing_values > 0])
    
    download_csv_button(df, f"ersilia_{name.lower()}_complete.csv", f"📥 Download {name} Data")


def _show_all_tables(tables):
    """Show all tables with selector"""
    st.subheader("All Public Tables")
    
    selected_table = st.selectbox("Select table to view:", list(tables.keys()))
    
    if selected_table:
        df_selected = tables[selected_table]
        st.dataframe(df_selected, use_container_width=True)
        st.write(f"**Shape:** {df_selected.shape}")
        st.write(f"**Columns:** {list(df_selected.columns)}")
        
        filename = f"ersilia_{selected_table.lower().replace(' ', '_')}.csv"
        download_csv_button(df_selected, filename, f"📥 Download {selected_table} Data")