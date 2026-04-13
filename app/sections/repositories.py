"""
Repository Analysis section of the Streamlit app.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from components.metrics import display_repo_metrics
from components.download_buttons import download_html_button, download_csv_button


def show(df_repos, repo_timeline, contributor_stats, df_projects=None):
    """Display repository analysis section"""
    st.markdown('<h2 class="sub-header">Repository Analysis</h2>', unsafe_allow_html=True)
    
    display_repo_metrics(df_repos)
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📅 Creation Timeline", 
        "⭐ Popularity Metrics", 
        "👥 Contributors",
        "🔗 Projects & Repos"
    ])
    
    with tab1:
        _show_creation_timeline(df_repos, repo_timeline)
    
    with tab2:
        _show_popularity_metrics(df_repos)
    
    with tab3:
        _show_contributors(df_repos, contributor_stats)
    
    with tab4:
        if df_projects is not None:
            _show_projects_repos_relationship(df_repos, df_projects)
        else:
            st.info("Projects data not available for this analysis")


def _show_creation_timeline(df_repos, repo_timeline):
    """Show repository creation timeline"""
    st.subheader("Repository Creation Timeline")
    
    if repo_timeline is not None:
        period_counts = repo_timeline['period_counts']
        repos_with_dates = repo_timeline['repos_with_dates']
        
        # Frequency by quarter
        fig_freq = px.bar(
            x=period_counts.index.astype(str),
            y=period_counts.values,
            title="Repository Creation Frequency by Quarter",
            labels={'x': 'Quarter', 'y': 'Number of Repositories'},
            color=period_counts.values,
            color_continuous_scale='Viridis',
            text=period_counts.values
        )
        fig_freq.update_traces(textposition='outside')
        fig_freq.update_layout(xaxis_tickangle=45, coloraxis_showscale=False)
        st.plotly_chart(fig_freq, use_container_width=True)
        
        # Frequency by year
        creation_by_year = repos_with_dates['start_year'].value_counts().sort_index()
        
        fig_yearly = px.bar(
            x=creation_by_year.index,
            y=creation_by_year.values,
            title="Repository Creation Frequency by Year",
            labels={'x': 'Year', 'y': 'Number of Repositories'},
            color=creation_by_year.values,
            color_continuous_scale='Plasma',
            text=creation_by_year.values
        )
        fig_yearly.update_traces(textposition='outside')
        fig_yearly.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_yearly, use_container_width=True)
        
        # Cumulative growth
        fig_cumulative = px.line(
            repos_with_dates,
            x='creation_date',
            y='cumulative',
            title="Cumulative Repository Growth",
            labels={'creation_date': 'Date', 'cumulative': 'Total Repositories'},
            markers=True
        )
        st.plotly_chart(fig_cumulative, use_container_width=True)
        
        # Statistics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Quarter with most creations", 
                     f"{period_counts.idxmax()}", 
                     f"{period_counts.max()} repos")
        with col2:
            st.metric("Average per quarter", f"{period_counts.mean():.1f}")
        with col3:
            st.metric("Median per quarter", f"{period_counts.median():.0f}")
        
        # Download options
        col1, col2, col3 = st.columns(3)
        with col1:
            download_html_button(fig_freq, "ersilia_repo_frequency.html", "📥 Download Quarterly Chart")
        with col2:
            download_html_button(fig_yearly, "ersilia_repo_yearly.html", "📥 Download Yearly Chart")
        with col3:
            download_html_button(fig_cumulative, "ersilia_repo_growth.html", "📥 Download Growth Chart")
    else:
        st.info("Repository creation dates not available. Please provide GitHub token to fetch this data.")


def _show_popularity_metrics(df_repos):
    """Show repository popularity metrics"""
    st.subheader("Repository Popularity Metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        top_stars = df_repos.nlargest(10, 'stars')[['name', 'stars', 'forks', 'description']]
        fig_stars = px.bar(
            top_stars,
            x='stars',
            y='name',
            orientation='h',
            title="Top 10 Repositories by Stars",
            color='stars',
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig_stars, use_container_width=True)
        download_html_button(fig_stars, "ersilia_top_stars.html", "📥 Download Stars Chart", key="stars")
    
    with col2:
        top_forks = df_repos.nlargest(10, 'forks')[['name', 'forks', 'stars', 'description']]
        fig_forks = px.bar(
            top_forks,
            x='forks',
            y='name',
            orientation='h',
            title="Top 10 Repositories by Forks",
            color='forks',
            color_continuous_scale='Plasma'
        )
        st.plotly_chart(fig_forks, use_container_width=True)
        download_html_button(fig_forks, "ersilia_top_forks.html", "📥 Download Forks Chart", key="forks")


def _show_contributors(df_repos, contributor_stats):
    """Show contributor analysis"""
    st.subheader("Contributor Analysis")
    
    if contributor_stats is not None:
        st.metric("Total Unique Contributors", contributor_stats['unique_contributors'])
        st.metric("Average Contributors per Repo", f"{contributor_stats['avg_per_repo']:.2f}")
        st.metric("Total Contributor Appearances", len(contributor_stats['contrib_name']))
        
        # Top contributors
        top_contrib = contributor_stats['contrib_counts'].head(15)
        fig_contrib = px.bar(
            x=top_contrib.values,
            y=top_contrib.index,
            orientation='h',
            title="Top Contributors by Repository Count",
            labels={'x': 'Number of Repositories', 'y': 'Contributor'},
            color=top_contrib.values,
            color_continuous_scale='Reds'
        )
        fig_contrib.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig_contrib, use_container_width=True)
        
        # Repos with most contributors
        st.subheader("📊 Repositories with Most Contributors")
        top_repos_contrib = df_repos.nlargest(10, 'contributors')[['name', 'contributors', 'stars', 'forks']]
        st.dataframe(top_repos_contrib, use_container_width=True)
        
        download_html_button(fig_contrib, "ersilia_contributors.html", "📥 Download Contributors Chart")
        
        # Download contributor data
        contrib_df = pd.DataFrame({
            'Contributor': contributor_stats['contrib_counts'].index,
            'Repository Count': contributor_stats['contrib_counts'].values
        })
        download_csv_button(contrib_df, "ersilia_contributors.csv", "📥 Download Contributor Data")
    else:
        st.info("Contributor data not available")


def _show_projects_repos_relationship(df_repos, df_projects):
    """Show relationship between projects and repositories"""
    st.subheader("Projects & Repositories Relationship")
    
    # Map project IDs to names
    project_names = dict(zip(df_projects['airtable_id'], df_projects['name']))
    df_repos_copy = df_repos.copy()
    df_repos_copy['project_name'] = df_repos_copy['projects'].map(project_names)
    
    repos_with_projects = df_repos_copy[df_repos_copy['projects'].notna()]
    projects_counts = repos_with_projects['project_name'].value_counts()
    
    # Basic stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Projects with repos", len(projects_counts))
    with col2:
        st.metric("Repos with project", len(repos_with_projects))
    with col3:
        st.metric("Repos without project", len(df_repos) - len(repos_with_projects))
    with col4:
        st.metric("Projects with >1 repo", len(projects_counts[projects_counts > 1]))
    
    # Projects with multiple repos
    projects_with_multiple = projects_counts[projects_counts > 1]
    
    if not projects_with_multiple.empty:
        fig_projects = px.bar(
            x=projects_with_multiple.values,
            y=projects_with_multiple.index,
            orientation='h',
            title="Projects with more than one repository",
            labels={'x': 'Number of repositories', 'y': 'Project'},
            color=projects_with_multiple.values,
            color_continuous_scale='Reds'
        )
        fig_projects.update_layout(height=600, yaxis={'categoryorder': 'total ascending'}, coloraxis_showscale=False)
        fig_projects.update_traces(texttemplate='%{x}', textposition='outside')
        st.plotly_chart(fig_projects, use_container_width=True)
        
        download_html_button(fig_projects, "ersilia_projects_repos.html", "📥 Download Projects-Repos Chart")
    
    # Status comparison
    st.subheader("Status Comparison: Projects vs Repositories")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Project status pie
        project_status = df_projects['status'].value_counts(dropna=True)
        fig_project_pie = px.pie(
            values=project_status.values,
            names=project_status.index,
            title="Project Status",
            hole=0.3,
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_project_pie, use_container_width=True)
    
    with col2:
        # Repository status pie
        repo_status = df_repos['status'].value_counts(dropna=True)
        fig_repo_pie = px.pie(
            values=repo_status.values,
            names=repo_status.index,
            title="Repository Status",
            hole=0.3,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig_repo_pie, use_container_width=True)
    
    # Heatmap correlation
    st.subheader("Project Status vs Repository Status Heatmap")
    
    project_status_dict = dict(zip(df_projects['airtable_id'], df_projects['status']))
    df_repos_copy['project_status'] = df_repos_copy['projects'].map(project_status_dict)
    
    project_repo_status = df_repos_copy[df_repos_copy['projects'].notna()].groupby(
        ['project_status', 'status']
    ).size().reset_index(name='count')
    
    pivot_status = pd.pivot_table(
        project_repo_status,
        values='count',
        index='project_status',
        columns='status',
        aggfunc='sum',
        fill_value=0
    )
    
    if not pivot_status.empty:
        fig_heatmap = px.imshow(
            pivot_status,
            text_auto=True,
            aspect="auto",
            color_continuous_scale='Blues',
            title="Project Status vs Repository Status",
            labels=dict(x="Repository Status", y="Project Status", color="Count")
        )
        fig_heatmap.update_layout(height=500)
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        download_html_button(fig_heatmap, "ersilia_status_heatmap.html", "📥 Download Heatmap")
        
        # Show correlation table
        with st.expander("View Correlation Data"):
            st.dataframe(pivot_status)
            download_csv_button(pivot_status.reset_index(), "ersilia_status_correlation.csv", "📥 Download Correlation Data")
    else:
        st.info("Insufficient data for status correlation heatmap")
    
    # Show repositories per project
    with st.expander("📋 Repositories per Project (First 10)"):
        repos_per_project = df_repos_copy.groupby('project_name')['name'].apply(list).reset_index(name='repo_names')
        repos_per_project = repos_per_project[repos_per_project['project_name'].notna()].head(10)
        
        for i, row in repos_per_project.iterrows():
            with st.container(border=True):
                st.write(f"**{row['project_name']}** ({len(row['repo_names'])} repositories)")
                st.caption(", ".join(row['repo_names'][:5]) + ("..." if len(row['repo_names']) > 5 else ""))