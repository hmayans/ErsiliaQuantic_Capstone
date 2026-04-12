"""
Visualization functions for Ersilia analytics.
All plotting functions return plotly figures.
"""
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# ============================================
# PROJECT LIFECYCLE VISUALIZATIONS
# ============================================

def plot_project_timeline(df_projects):
    """
    Create project timeline Gantt chart.
    
    Args:
        df_projects (pd.DataFrame): Projects DataFrame with start_date, end_date, name, status
        
    Returns:
        plotly.graph_objects.Figure: Timeline figure
    """
    df_sorted = df_projects.sort_values('start_date', ascending=True)
    
    color_map = {
        'Done': "#58b358",
        'In progress': "#5b74aa",
        'Stuck': "#a84848",
        'Todo': "#ab63fa"
    }
    
    fig = px.timeline(
        df_sorted,
        x_start="start_date",
        x_end="end_date",
        y="name",
        color="status",
        color_discrete_map=color_map,
        title="Project Timelines",
        labels={"name": "Project Name", "start_date": "Start Date", "end_date": "End Date"},
        hover_data={"start_date": True, "end_date": True, "status": True, "duration_days": True}
    )
    
    fig.update_yaxes(
        autorange="reversed",
        categoryorder="array",
        categoryarray=df_sorted['name'].tolist()
    )
    
    fig.update_xaxes(
        dtick="M3",
        tickformat="Q%q '%Y"
    )
    
    # Add today line
    today_date = pd.to_datetime('today').normalize()
    fig.add_shape(
        type="line",
        x0=today_date,
        x1=today_date,
        y0=0,
        y1=1,
        yref='paper',
        line=dict(color="Red", width=2, dash="dashdot")
    )
    fig.add_annotation(
        x=today_date,
        y=1,
        yref='paper',
        text="Today",
        showarrow=False,
        yshift=18
    )
    
    return fig


def plot_project_status(df_projects):
    """
    Create project status distribution pie chart.
    
    Args:
        df_projects (pd.DataFrame): Projects DataFrame with status column
        
    Returns:
        plotly.graph_objects.Figure: Status distribution figure
    """
    status_counts = df_projects['status'].value_counts().reset_index()
    status_counts.columns = ['status', 'count']
    
    color_map = {
        'Done': "#58b358",
        'In progress': "#5b74aa",
        'Stuck': "#a84848",
        'Todo': "#ab63fa"
    }
    
    fig = px.pie(
        status_counts,
        values='count',
        names='status',
        title='Project Status Distribution',
        color='status',
        color_discrete_map=color_map,
        hole=0.3
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    
    return fig


# ============================================
# PUBLICATION VISUALIZATIONS
# ============================================

def plot_journal_impact(df_publications, min_articles=2):
    """
    Create journal impact score bar chart.
    
    Args:
        df_publications (pd.DataFrame): Publications DataFrame
        min_articles (int): Minimum number of articles per journal to include
        
    Returns:
        tuple: (journal_stats_df, figure)
    """
    df = df_publications.copy()
    df['citations'] = pd.to_numeric(df['citations'], errors='coerce').fillna(0)
    
    journal_stats = df.groupby('journal').agg(
        total_citations=('citations', 'sum'),
        article_count=('title', 'count'),
        average_citations=('citations', 'mean')
    ).round(2)
    
    journal_stats = journal_stats[journal_stats['article_count'] >= min_articles]
    journal_stats = journal_stats.sort_values('average_citations', ascending=False)
    
    fig = px.bar(
        journal_stats.head(15),
        x='average_citations',
        y=journal_stats.head(15).index,
        orientation='h',
        title='Journal Impact Score (Avg. Citations per Article)',
        labels={
            'average_citations': 'Average Citations per Ersilia Article',
            'journal': 'Journal Name'
        },
        hover_data={
            'article_count': True,
            'total_citations': True,
            'average_citations': ':.2f'
        },
        color_discrete_sequence=['#ff4d63']
    )
    
    fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    
    return journal_stats, fig


def plot_publication_relevance(df, w_citations=0.25, w_senior=0.2, w_african=0.35, w_research=0.2, top_n=10):
    """
    Calculate and plot publication relevance scores.
    
    Args:
        df (pd.DataFrame): Publications DataFrame
        w_citations (float): Weight for citations percentile
        w_senior (float): Weight for senior author
        w_african (float): Weight for African collaboration
        w_research (float): Weight for research type
        top_n (int): Number of top publications to show
        
    Returns:
        tuple: (df_with_scores, figure)
    """
    YES_VALUES = {'yes', 'true', '1'}
    df = df.copy()
    
    # Create indicator columns
    df['citations'] = pd.to_numeric(df['citations'], errors='coerce').fillna(0)
    df['is_senior'] = df['senior'].str.lower().str.strip().isin(YES_VALUES).fillna(False).astype(int)
    df['is_african_collaboration'] = df['african_collaboration'].str.lower().str.strip().isin(YES_VALUES).fillna(False).astype(int)
    df['is_research'] = df['type'].str.lower().str.strip().isin({'research'}).fillna(False).astype(int)
    
    # Calculate percentile for citations
    df['citations_percentile'] = df['citations'].rank(pct=True).round(2)
    
    # Calculate relevance score
    df['relevance_score'] = (
        df['citations_percentile'] * w_citations +
        df['is_senior'] * w_senior +
        df['is_african_collaboration'] * w_african +
        df['is_research'] * w_research
    ).round(2)
    
    top_pubs = df.sort_values('relevance_score', ascending=False).head(top_n)
    
    # Create figure
    fig = px.bar(
        top_pubs,
        x='relevance_score',
        y='title',
        orientation='h',
        title=f'Top {top_n} Publications by Relevance Score',
        hover_data=['citations', 'is_senior', 'is_african_collaboration'],
        color='relevance_score',
        color_continuous_scale='Viridis'
    )
    
    # Add weights annotation
    weights_text = (
        f"<b>Relevance Score Weights:</b><br>"
        f"Citations: {w_citations:.0%}<br>"
        f"Senior Author: {w_senior:.0%}<br>"
        f"African Collab: {w_african:.0%}<br>"
        f"Research Type: {w_research:.0%}"
    )
    
    fig.add_annotation(
        text=weights_text,
        xref="paper", yref="paper",
        x=0.98, y=1.08,
        align='left',
        bgcolor="rgba(255,255,255,0.8)",
        bordercolor="black",
        borderwidth=1
    )
    
    fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    
    return df, fig


# ============================================
# REPOSITORY VISUALIZATIONS
# ============================================

def plot_repo_timeline(df_repos):
    """
    Create repository timeline visualizations.
    
    Args:
        df_repos (pd.DataFrame): Repositories DataFrame with start_date
        
    Returns:
        tuple: (frequency_fig, cumulative_fig, yearly_fig)
    """
    if 'start_date' not in df_repos.columns:
        return None, None, None
    
    df = df_repos.copy()
    df['start_period'] = df['start_date'].dt.to_period('Q')
    period_counts = df['start_period'].value_counts().sort_index()
    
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
    fig_freq.update_layout(
        xaxis_tickangle=45,
        coloraxis_showscale=False,
        height=500
    )
    
    # Cumulative growth
    repos_with_dates = df.sort_values('start_date')
    repos_with_dates['cumulative'] = range(1, len(repos_with_dates) + 1)
    
    fig_cumulative = px.line(
        repos_with_dates,
        x='start_date',
        y='cumulative',
        title="Cumulative Repository Growth",
        labels={'start_date': 'Date', 'cumulative': 'Total Repositories'},
        markers=True
    )
    fig_cumulative.update_layout(height=400)
    
    # Yearly frequency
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
    fig_yearly.update_layout(height=400, coloraxis_showscale=False)
    
    return fig_freq, fig_cumulative, fig_yearly


def plot_repo_contributors(df_repos, top_n=20):
    """
    Analyze and plot repository contributors.
    
    Args:
        df_repos (pd.DataFrame): Repositories DataFrame with contributor_names
        top_n (int): Number of top contributors to show
        
    Returns:
        plotly.graph_objects.Figure: Contributors figure
    """
    if 'contributor_names' not in df_repos.columns:
        fig = go.Figure()
        fig.add_annotation(text="No contributor data available", x=0.5, y=0.5, showarrow=False)
        return fig
    
    # Process contributors
    contrib_name = df_repos['contributor_names'].str.split(',').explode().str.strip()
    contrib_name = contrib_name[contrib_name.notna()]
    contrib_counts = contrib_name.value_counts()
    
    print(f"Total unique contributors: {len(contrib_counts)}")
    print(f"Total contributor appearances: {len(contrib_name)}")
    print(f"Average contributors per repo: {len(contrib_name)/len(df_repos):.2f}")
    
    # Top contributors
    top_contributors = contrib_counts.head(top_n)
    
    fig = px.bar(
        x=top_contributors.values,
        y=top_contributors.index,
        orientation='h',
        title=f'Top {top_n} Contributors by Repository Count',
        labels={'x': 'Number of Repositories', 'y': 'Contributor'},
        color=top_contributors.values,
        color_continuous_scale='Reds'
    )
    
    fig.update_layout(
        height=600,
        yaxis={'categoryorder': 'total ascending'},
        coloraxis_showscale=False
    )
    
    fig.update_traces(texttemplate='%{x}', textposition='outside')
    
    return fig


def plot_repo_health(df_repos):
    """
    Create repository health visualizations (stars, forks, commits).
    
    Args:
        df_repos (pd.DataFrame): Repositories DataFrame with metrics
        
    Returns:
        plotly.graph_objects.Figure: Combined health figure
    """
    metrics = ['stars', 'forks', 'open_issues', 'subscribers', 'total_commits']
    
    # Print statistics
    for metric in metrics:
        if metric in df_repos.columns:
            print(f"\n{metric.upper()}:")
            print(f"  Total: {df_repos[metric].sum():,}")
            print(f"  Avg: {df_repos[metric].mean():.2f}")
            print(f"  Median: {df_repos[metric].median():.2f}")
    
    # Create correlation subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Stars vs Forks', 'Stars vs Subscribers',
                        'Total Commits vs Open Issues', 'Stars vs Total Commits')
    )
    
    if 'stars' in df_repos.columns and 'forks' in df_repos.columns:
        fig.add_trace(
            go.Scatter(
                x=df_repos['stars'], y=df_repos['forks'],
                mode='markers',
                marker=dict(color='blue', opacity=0.6),
                text=df_repos['name'],
                hovertemplate='%{text}<br>Stars: %{x}<br>Forks: %{y}<extra></extra>'
            ),
            row=1, col=1
        )
    
    if 'stars' in df_repos.columns and 'subscribers' in df_repos.columns:
        fig.add_trace(
            go.Scatter(
                x=df_repos['stars'], y=df_repos['subscribers'],
                mode='markers',
                marker=dict(color='green', opacity=0.6),
                text=df_repos['name'],
                hovertemplate='%{text}<br>Stars: %{x}<br>Subscribers: %{y}<extra></extra>'
            ),
            row=1, col=2
        )
    
    if 'total_commits' in df_repos.columns and 'open_issues' in df_repos.columns:
        fig.add_trace(
            go.Scatter(
                x=df_repos['total_commits'], y=df_repos['open_issues'],
                mode='markers',
                marker=dict(color='red', opacity=0.6),
                text=df_repos['name'],
                hovertemplate='%{text}<br>Commits: %{x}<br>Issues: %{y}<extra></extra>'
            ),
            row=2, col=1
        )
    
    if 'stars' in df_repos.columns and 'total_commits' in df_repos.columns:
        fig.add_trace(
            go.Scatter(
                x=df_repos['stars'], y=df_repos['total_commits'],
                mode='markers',
                marker=dict(color='purple', opacity=0.6),
                text=df_repos['name'],
                hovertemplate='%{text}<br>Stars: %{x}<br>Commits: %{y}<extra></extra>'
            ),
            row=2, col=2
        )
    
    fig.update_layout(height=800, title_text='Repository Health Metrics', showlegend=False)
    
    # Update axis labels
    fig.update_xaxes(title_text="Stars", row=1, col=1)
    fig.update_yaxes(title_text="Forks", row=1, col=1)
    fig.update_xaxes(title_text="Stars", row=1, col=2)
    fig.update_yaxes(title_text="Subscribers", row=1, col=2)
    fig.update_xaxes(title_text="Total Commits", row=2, col=1)
    fig.update_yaxes(title_text="Open Issues", row=2, col=1)
    fig.update_xaxes(title_text="Stars", row=2, col=2)
    fig.update_yaxes(title_text="Total Commits", row=2, col=2)
    
    return fig


def plot_repos_per_project(df_repos, df_projects):
    """
    Analyze and visualize repositories per project.
    
    Args:
        df_repos (pd.DataFrame): Repositories DataFrame
        df_projects (pd.DataFrame): Projects DataFrame
        
    Returns:
        tuple: (projects_fig, status_compare_fig, heatmap_fig)
    """
    # Map project IDs to names
    project_names = dict(zip(df_projects['airtable_id'], df_projects['name']))
    df_repos = df_repos.copy()
    df_repos['project_name'] = df_repos['projects'].map(project_names)
    
    repos_with_projects = df_repos[df_repos['projects'].notna()]
    projects_counts = repos_with_projects['project_name'].value_counts()
    
    print(f"Total projects with repositories: {len(projects_counts)}")
    print(f"Total repositories with assigned project: {len(repos_with_projects)}")
    print(f"Repositories without assigned project: {len(df_repos) - len(repos_with_projects)}")
    
    projects_with_multiple = projects_counts[projects_counts > 1]
    print(f"Projects with more than one repository: {len(projects_with_multiple)}")
    
    # Bar chart of projects with multiple repos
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
    
    # Status comparison
    project_status = df_projects['status'].value_counts(dropna=True)
    repo_status = df_repos['status'].value_counts(dropna=True)
    
    fig_status = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Project Status', 'Repository Status'),
        specs=[[{"type": "pie"}, {"type": "pie"}]]
    )
    
    fig_status.add_trace(
        go.Pie(
            labels=project_status.index,
            values=project_status.values,
            hole=0.3,
            textinfo='percent+label',
            marker=dict(colors=px.colors.qualitative.Set2)
        ),
        row=1, col=1
    )
    
    fig_status.add_trace(
        go.Pie(
            labels=repo_status.index,
            values=repo_status.values,
            hole=0.3,
            textinfo='percent+label',
            marker=dict(colors=px.colors.qualitative.Set3)
        ),
        row=1, col=2
    )
    
    fig_status.update_layout(height=500, title_text="Status comparison: Projects vs Repositories", showlegend=False)
    
    # Heatmap correlation
    project_status_dict = dict(zip(df_projects['airtable_id'], df_projects['status']))
    df_repos['project_status'] = df_repos['projects'].map(project_status_dict)
    
    project_repo_status = df_repos[df_repos['projects'].notna()].groupby(
        ['project_name', 'project_status', 'status']
    ).size().reset_index(name='count')
    
    pivot_status = pd.pivot_table(
        project_repo_status,
        values='count',
        index='project_status',
        columns='status',
        aggfunc='sum',
        fill_value=0
    )
    
    fig_heatmap = px.imshow(
        pivot_status,
        text_auto=True,
        aspect="auto",
        color_continuous_scale='Blues',
        title="Project Status vs Repository Status",
        labels=dict(x="Repository Status", y="Project Status", color="Count")
    )
    fig_heatmap.update_layout(height=500)
    
    return fig_projects, fig_status, fig_heatmap


# ============================================
# COMMUNITY VISUALIZATIONS
# ============================================

def plot_community_analysis_comprehensive(df):
    """
    Create comprehensive community analysis with multiple visualizations.
    
    Args:
        df (pd.DataFrame): Community DataFrame with start_date, end_date, role, etc.
        
    Returns:
        list: List of plotly figures
    """
    df = df.copy()
    figures = []
    
    # Calculate duration
    df['duration_days'] = np.where(
        df['end_date'].notna(),
        (df['end_date'] - df['start_date']).dt.days,
        np.nan
    )
    
    print("\n📊 BASIC DATA:")
    print(f"Total records: {len(df)}")
    ongoing = df['end_date'].isna().sum()
    ended = df['end_date'].notna().sum()
    print(f"Ongoing collaborations: {ongoing} ({ongoing/len(df)*100:.1f}%)")
    print(f"Ended collaborations: {ended} ({ended/len(df)*100:.1f}%)")
    
    # 1. TEMPORAL ANALYSIS
    print("\n" + "=" * 60)
    print("1. TEMPORAL ANALYSIS")
    print("=" * 60)
    
    starts_by_quarter = df['start_q_y'].value_counts().sort_index()
    
    fig_temp = go.Figure()
    fig_temp.add_trace(go.Bar(
        x=starts_by_quarter.index.astype(str),
        y=starts_by_quarter.values,
        name='New incorporations',
        marker_color='green',
        text=starts_by_quarter.values,
        textposition='auto'
    ))
    
    fig_temp.update_layout(
        title='Incorporations per quarter',
        xaxis_title='Quarter',
        yaxis_title='Number of incorporations',
        xaxis_tickangle=45
    )
    figures.append(fig_temp)
    
    print(f"Quarter with most incorporations: {starts_by_quarter.idxmax()} ({starts_by_quarter.max()})")
    print(f"Quarter with least incorporations: {starts_by_quarter.idxmin()} ({starts_by_quarter.min()})")
    print(f"Average incorporations per quarter: {starts_by_quarter.mean():.1f}")
    
    # 2. STARTS AND ENDS PER QUARTER
    print("\n" + "=" * 60)
    print("2. STARTS AND ENDS PER QUARTER")
    print("=" * 60)
    
    df_ended = df[df['end_date'].notna()].copy()
    ends_by_quarter = df_ended['end_q_y'].value_counts().sort_index() if not df_ended.empty else pd.Series(dtype=int)
    
    fig_flow_grouped = go.Figure()
    
    quarters = sorted(set(list(starts_by_quarter.index.astype(str)) + 
                         list(ends_by_quarter.index.astype(str) if not df_ended.empty else [])))
    
    starts_values = [starts_by_quarter.get(pd.Period(q), 0) for q in quarters]
    ends_values = [ends_by_quarter.get(pd.Period(q), 0) for q in quarters]
    
    fig_flow_grouped.add_trace(go.Bar(
        x=quarters,
        y=starts_values,
        name='Collaboration starts',
        marker_color='green'
    ))
    
    if not df_ended.empty:
        fig_flow_grouped.add_trace(go.Bar(
            x=quarters,
            y=ends_values,
            name='Collaboration ends',
            marker_color='red'
        ))
    
    fig_flow_grouped.update_layout(
        title='Starts and ends per quarter',
        xaxis_title='Quarter',
        yaxis_title='Count',
        barmode='group',
        xaxis_tickangle=45
    )
    figures.append(fig_flow_grouped)
    
    print(f"Total collaboration starts: {starts_by_quarter.sum()}")
    print(f"Total collaboration ends: {ends_by_quarter.sum()}")
    
    # 3. NET FLOW ANALYSIS
    print("\n" + "=" * 60)
    print("3. NET FLOW ANALYSIS")
    print("=" * 60)
    
    all_quarters = sorted(set(list(starts_by_quarter.index) + list(ends_by_quarter.index)))
    net_change = []
    for q in all_quarters:
        starts = starts_by_quarter.get(q, 0)
        ends = ends_by_quarter.get(q, 0)
        net_change.append(starts - ends)
    
    fig_net_flow = go.Figure()
    fig_net_flow.add_trace(go.Bar(
        x=[str(q) for q in all_quarters],
        y=net_change,
        name='Net flow',
        marker_color=['green' if x >= 0 else 'red' for x in net_change]
    ))
    
    fig_net_flow.update_layout(
        title='Net flow per quarter (Starts - Ends)',
        xaxis_title='Quarter',
        yaxis_title='Net flow',
        xaxis_tickangle=45
    )
    figures.append(fig_net_flow)
    
    total_starts = starts_by_quarter.sum()
    total_ends = ends_by_quarter.sum()
    current_active = total_starts - total_ends
    
    print(f"Total starts: {total_starts}")
    print(f"Total ends: {total_ends}")
    print(f"Current active members: {current_active}")
    print(f"Retention rate: {(1 - total_ends/total_starts)*100:.1f}%" if total_starts > 0 else "N/A")
    
    # 4. COLLABORATION DURATION
    print("\n" + "=" * 60)
    print("4. COLLABORATION DURATION")
    print("=" * 60)
    
    if not df_ended.empty:
        df_ended['duration_months'] = df_ended['duration_days'] / 30.44
        
        fig_duration = px.histogram(
            df_ended,
            x='duration_months',
            nbins=20,
            title='Collaboration duration distribution (months)',
            labels={'duration_months': 'Duration (months)', 'count': 'Count'},
            color_discrete_sequence=['purple']
        )
        
        mean_duration = df_ended['duration_months'].mean()
        fig_duration.add_vline(
            x=mean_duration,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Average: {mean_duration:.1f} months"
        )
        figures.append(fig_duration)
        
        print(f"Average duration: {df_ended['duration_months'].mean():.1f} months")
        print(f"Median duration: {df_ended['duration_months'].median():.1f} months")
        print(f"Minimum: {df_ended['duration_months'].min():.1f} months")
        print(f"Maximum: {df_ended['duration_months'].max():.1f} months")
        print(f"Ended collaborations analyzed: {len(df_ended)}")
    
    # 5. ROLE DISTRIBUTION
    print("\n" + "=" * 60)
    print("5. ROLE DISTRIBUTION")
    print("=" * 60)
    
    roles = df['role'].str.split('|').explode().str.strip()
    role_counts = roles.value_counts()
    
    fig_roles = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "pie"}, {"type": "bar"}]],
        subplot_titles=('Distribution by role', 'Count by role')
    )
    
    fig_roles.add_trace(
        go.Pie(
            labels=role_counts.index,
            values=role_counts.values,
            hole=0.3,
            showlegend=False,
            textinfo='percent+label'
        ),
        row=1, col=1
    )
    
    fig_roles.add_trace(
        go.Bar(
            x=role_counts.index,
            y=role_counts.values,
            marker_color='#ff4d63',
            showlegend=False,
            text=role_counts.values,
            textposition='auto'
        ),
        row=1, col=2
    )
    
    fig_roles.update_layout(
        title_text='Role Distribution',
        showlegend=False,
        height=500
    )
    fig_roles.update_xaxes(tickangle=45, row=1, col=2)
    figures.append(fig_roles)
    
    print(f"Unique roles: {len(role_counts)}")
    print("\nRole distribution:")
    for role, count in role_counts.items():
        percentage = (count / len(df)) * 100
        print(f"  - {role}: {count} ({percentage:.1f}%)")
    
    # 6. COMMUNITY FLOW - COMBINED
    print("\n" + "=" * 60)
    print("6. COMMUNITY FLOW - COMBINED")
    print("=" * 60)
    
    all_quarters = sorted(set(list(starts_by_quarter.index) + list(ends_by_quarter.index)))
    starts_data = [starts_by_quarter.get(q, 0) for q in all_quarters]
    ends_data = [ends_by_quarter.get(q, 0) for q in all_quarters]
    net_data = [s - e for s, e in zip(starts_data, ends_data)]
    quarters_str = [str(q) for q in all_quarters]
    
    fig_flow_combined = go.Figure()
    
    fig_flow_combined.add_trace(go.Bar(
        x=quarters_str,
        y=starts_data,
        name='Starts',
        marker_color='green'
    ))
    
    if not df_ended.empty:
        fig_flow_combined.add_trace(go.Bar(
            x=quarters_str,
            y=ends_data,
            name='Ends',
            marker_color='red'
        ))
    
    fig_flow_combined.add_trace(go.Scatter(
        x=quarters_str,
        y=net_data,
        mode='lines+markers',
        name='Net flow',
        line=dict(color='blue', width=3),
        marker=dict(size=8, symbol='diamond')
    ))
    
    fig_flow_combined.update_layout(
        title='Starts, ends and net flow per quarter',
        xaxis_title='Quarter',
        yaxis_title='Count',
        barmode='group',
        xaxis_tickangle=45
    )
    figures.append(fig_flow_combined)
    
    # 7. DEMOGRAPHIC ANALYSIS
    print("\n" + "=" * 60)
    print("7. DEMOGRAPHIC ANALYSIS")
    print("=" * 60)
    
    demo_traces = []
    demo_titles = []
    
    if 'gender' in df.columns and not df['gender'].isna().all():
        gender_counts = df['gender'].value_counts()
        demo_traces.append(
            go.Bar(x=gender_counts.index, y=gender_counts.values, marker_color='lightcoral')
        )
        demo_titles.append('Gender distribution')
        print(f"\nGender distribution:")
        for gender, count in gender_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  - {gender}: {count} ({percentage:.1f}%)")
    
    # Check for country column
    country_col = None
    for col in ['country_(from_country)', 'country']:
        if col in df.columns and not df[col].isna().all():
            country_col = col
            break
    
    if country_col:
        country_counts = df[country_col].value_counts().head(10)
        demo_traces.append(
            go.Bar(x=country_counts.index, y=country_counts.values, marker_color='lightblue')
        )
        demo_titles.append('Top 10 countries')
        print(f"\nTop 10 countries:")
        for country, count in country_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  - {country}: {count} ({percentage:.1f}%)")
    
    # Check for organization column
    org_col = None
    for col in ['name_(from_org)', 'organisation', 'organization']:
        if col in df.columns and not df[col].isna().all():
            org_col = col
            break
    
    if org_col:
        org_counts = df[org_col].value_counts().head(10)
        demo_traces.append(
            go.Bar(x=org_counts.index, y=org_counts.values, marker_color='lightgreen')
        )
        demo_titles.append('Top 10 organizations')
        print(f"\nTop 10 organizations:")
        for org, count in org_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  - {org}: {count} ({percentage:.1f}%)")
    
    if demo_traces:
        fig_demo = make_subplots(
            rows=1, cols=len(demo_traces),
            subplot_titles=demo_titles
        )
        
        for i, trace in enumerate(demo_traces, 1):
            fig_demo.add_trace(trace, row=1, col=i)
            fig_demo.update_xaxes(tickangle=45, row=1, col=i)
        
        fig_demo.update_layout(height=400, showlegend=False)
        figures.append(fig_demo)
    
    return figures


# ============================================
# GRANTS VISUALIZATIONS
# ============================================

def plot_grant_status_summary(df, show_amounts=True):
    """
    Create grant status summary visualizations.
    
    Args:
        df (pd.DataFrame): Grants DataFrame with status_category
        show_amounts (bool): Whether to show amount labels
        
    Returns:
        plotly.graph_objects.Figure: Combined figure
    """
    # Ensure status_category exists
    if 'status_category' not in df.columns:
        # Create status categories
        status_categories = {
            'granted': ['Accepted'],
            'rejected': ['Rejected', "Won't do", 'Cancelled'],
            'pending': ['Pending', 'To check', 'To do']
        }
        
        def categorize_status(status):
            if status in status_categories['granted']:
                return 'granted'
            elif status in status_categories['rejected']:
                return 'rejected'
            elif status in status_categories['pending']:
                return 'pending'
            return 'other'
        
        df = df.copy()
        df['status_category'] = df['status'].apply(categorize_status)
    
    # Calculate summary
    status_summary = df.groupby('status_category').agg(
        count=('airtable_id', 'count'),
        total_requested=('total_amount', 'sum'),
        total_ersilia_requested=('ersilia_amount', 'sum'),
        avg_total_amount=('total_amount', 'mean'),
        avg_ersilia_amount=('ersilia_amount', 'mean')
    ).round(2)
    
    total_count = status_summary['count'].sum()
    total_requested = status_summary['total_requested'].sum()
    total_ersilia_requested = status_summary['total_ersilia_requested'].sum()
    
    status_summary['pct_count'] = (status_summary['count'] / total_count * 100).round(1) if total_count > 0 else 0
    status_summary['pct_total_amount'] = (status_summary['total_requested'] / total_requested * 100).round(1) if total_requested > 0 else 0
    status_summary['pct_ersilia_amount'] = (status_summary['total_ersilia_requested'] / total_ersilia_requested * 100).round(1) if total_ersilia_requested > 0 else 0
    
    print("GRANTS STATUS SUMMARY")
    if show_amounts:
        print(status_summary)
    else:
        print("Monetary values hidden")
        print(status_summary[['count', 'pct_count', 'pct_total_amount', 'pct_ersilia_amount']])
    
    # Create figure
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Count of Applications', 'Total Amount Requested',
                        'Total Ersilia Amount Requested', 'Average Amounts'),
        specs=[[{'type': 'domain'}, {'type': 'domain'}],
               [{'type': 'bar'}, {'type': 'bar'}]]
    )
    
    # Pie charts
    fig.add_trace(
        go.Pie(
            labels=status_summary.index,
            values=status_summary['count'],
            hole=0.3,
            marker_colors=['#2E8B57', '#FFA500', '#DC143C'],
            textinfo='percent',
            name='Count'
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Pie(
            labels=status_summary.index,
            values=status_summary['total_ersilia_requested'],
            hole=0.3,
            marker_colors=['#2E8B57', '#FFA500', '#DC143C'],
            textinfo='percent',
            name='Total Ersilia Amount'
        ),
        row=1, col=2
    )
    
    # Bar charts
    bar_text_ersilia = status_summary['total_ersilia_requested'].apply(
        lambda x: f'{x:,.0f}€' if show_amounts else None
    )
    fig.add_trace(
        go.Bar(
            x=status_summary.index,
            y=status_summary['total_ersilia_requested'],
            name='Ersilia Amount',
            marker_color='#4682B4',
            text=bar_text_ersilia,
            textposition='auto'
        ),
        row=2, col=1
    )
    
    bar_text_avg_total = status_summary['avg_total_amount'].apply(
        lambda x: f'{x:,.0f}€' if show_amounts else None
    )
    bar_text_avg_ersilia = status_summary['avg_ersilia_amount'].apply(
        lambda x: f'{x:,.0f}€' if show_amounts else None
    )
    
    fig.add_trace(
        go.Bar(
            x=status_summary.index,
            y=status_summary['avg_total_amount'],
            name='Avg Total',
            marker_color='#2E8B57',
            text=bar_text_avg_total,
            textposition='auto'
        ),
        row=2, col=2
    )
    
    fig.add_trace(
        go.Bar(
            x=status_summary.index,
            y=status_summary['avg_ersilia_amount'],
            name='Avg Ersilia',
            marker_color='#FFA500',
            text=bar_text_avg_ersilia,
            textposition='auto'
        ),
        row=2, col=2
    )
    
    fig.update_layout(
        title_text='Grant Status Analysis',
        template='plotly_white',
        height=800,
        showlegend=True,
        barmode='group',
        legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5)
    )
    
    return fig


def plot_grant_organizations(df_grants, top_n=10):
    """
    Create organization-level grant visualizations.
    
    Args:
        df_grants (pd.DataFrame): Grants DataFrame
        top_n (int): Number of top organizations to show
        
    Returns:
        dict: Dictionary of figures
    """
    # Filter granted grants
    df_granted = df_grants[df_grants['status_category'] == 'granted'].copy()
    
    if df_granted.empty:
        fig = go.Figure()
        fig.add_annotation(text="No granted grants found", x=0.5, y=0.5, showarrow=False)
        return {'empty': fig}
    
    # Calculate percentages
    df_granted['percentage_ersilia'] = (df_granted['ersilia_amount'] / df_granted['total_amount'] * 100).round(2)
    
    # Group by organization
    org_col = 'acronym_(from_acronym_(from_org))'
    if org_col not in df_granted.columns:
        org_col = 'organisation'
    
    grants_summary = df_granted.groupby(org_col).agg(
        total_ersilia_amount=('ersilia_amount', 'sum'),
        total_grant_amount=('total_amount', 'sum'),
        num_grants=('airtable_id', 'count'),
        avg_amount=('total_amount', 'mean')
    ).round(2)
    
    grants_summary['overall_percentage'] = (
        grants_summary['total_ersilia_amount'] / grants_summary['total_grant_amount'] * 100
    ).round(2).fillna(0)
    
    grants_summary = grants_summary.sort_values('total_ersilia_amount', ascending=False)
    grants_summary = grants_summary.reset_index()
    
    print(f"Granted grants: {len(df_granted)}/{len(df_grants)} total ({len(df_granted)/len(df_grants)*100:.1f}%)")
    print(f"Total granted to Ersilia: {grants_summary['total_ersilia_amount'].sum():,.0f}€")
    
    figures = {}
    
    # 1. Bubble chart
    top_orgs = grants_summary.head(min(20, len(grants_summary)))
    
    fig_bubble = go.Figure()
    fig_bubble.add_trace(go.Scatter(
        x=top_orgs['num_grants'],
        y=top_orgs['total_ersilia_amount'],
        mode='markers',
        marker=dict(
            size=top_orgs['total_ersilia_amount'] / top_orgs['total_ersilia_amount'].max() * 50 + 10,
            color=top_orgs['overall_percentage'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="% Ersilia"),
            line=dict(width=1, color='DarkSlateGrey')
        ),
        text=top_orgs[org_col],
        hovertemplate='<b>%{text}</b><br>Grants: %{x}<br>Amount: %{y:,.0f}€<br>% Ersilia: %{marker.color:.1f}%<extra></extra>'
    ))
    
    fig_bubble.update_layout(
        title='Organizations: Grant Count vs Ersilia Funding',
        xaxis_title='Number of Grants',
        yaxis_title='Ersilia Amount (€)',
        height=500
    )
    figures['bubble'] = fig_bubble
    
    # 2. Stacked bar chart
    top_10 = grants_summary.head(top_n)
    other_amount = top_10['total_grant_amount'] - top_10['total_ersilia_amount']
    
    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        x=top_10[org_col],
        y=top_10['total_ersilia_amount'],
        name='Ersilia Share',
        marker_color='#2E8B57',
        text=top_10['overall_percentage'].apply(lambda x: f'{x:.1f}%'),
        textposition='inside'
    ))
    
    fig_bar.add_trace(go.Bar(
        x=top_10[org_col],
        y=other_amount,
        name='Other Partners',
        marker_color='#4682B4',
        textposition='inside'
    ))
    
    fig_bar.update_layout(
        title=f'Top {top_n} Organizations: Ersilia vs Other Partners',
        xaxis_title='Organization',
        yaxis_title='Amount (€)',
        barmode='stack',
        height=500,
        xaxis_tickangle=45
    )
    figures['bar'] = fig_bar
    
    # 3. Pie chart
    threshold = 2  # 2% threshold
    grants_summary['ersilia_pct'] = (grants_summary['total_ersilia_amount'] / grants_summary['total_ersilia_amount'].sum() * 100).round(1)
    
    big_orgs = grants_summary[grants_summary['ersilia_pct'] >= threshold]
    small_orgs = grants_summary[grants_summary['ersilia_pct'] < threshold]
    
    if not small_orgs.empty and len(big_orgs) > 1:
        others_data = pd.DataFrame({
            org_col: ['Others'],
            'total_ersilia_amount': [small_orgs['total_ersilia_amount'].sum()],
            'ersilia_pct': [small_orgs['ersilia_pct'].sum()]
        })
        plot_data = pd.concat([big_orgs, others_data])
    else:
        plot_data = grants_summary.head(15)
    
    fig_pie = go.Figure()
    fig_pie.add_trace(go.Pie(
        labels=plot_data[org_col],
        values=plot_data['total_ersilia_amount'],
        hole=0.4,
        textinfo='label+percent',
        hovertemplate='<b>%{label}</b><br>Amount: %{value:,.0f}€<br>Percentage: %{percent}<extra></extra>'
    ))
    
    fig_pie.update_layout(
        title='Distribution of Ersilia Funding by Organization',
        height=500,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
    )
    figures['pie'] = fig_pie
    
    return figures


# ============================================
# DONATIONS VISUALIZATIONS
# ============================================

def process_donations(df_donations):
    """
    Process and visualize donations data.
    
    Args:
        df_donations (pd.DataFrame): Donations DataFrame
        
    Returns:
        plotly.graph_objects.Figure: Currency distribution figure
    """
    if df_donations.empty:
        return None
    
    # Currency conversion
    currency_map = {'€': 'EUR', '£': 'GBP', '$': 'USD'}
    df = df_donations.copy()
    df['currency_code'] = df['currency'].map(currency_map)
    
    # Simple conversion (would need proper exchange rates in production)
    conversion_rates = {'EUR': 1, 'GBP': 1.15, 'USD': 0.95}
    df['amount_eur'] = df.apply(
        lambda row: row['amount'] * conversion_rates.get(row['currency_code'], 1),
        axis=1
    )
    
    # Currency distribution
    amount_by_currency = df.groupby('currency')['amount_eur'].sum().sort_values(ascending=False)
    
    fig = px.pie(
        values=amount_by_currency.values,
        names=amount_by_currency.index,
        title="Total Donations by Currency (converted to EUR)"
    )
    fig.update_traces(
        textinfo='label+percent+value',
        hovertemplate="Currency: %{label}<br>Amount: €%{value:,.2f}<br>Percentage: %{percent}"
    )
    
    print(f"\nTotal Donations in EUR: €{df['amount_eur'].sum():,.2f}")
    print("\nDonations by currency (EUR equivalent):")
    print(amount_by_currency)
    
    return fig
# # community analysis
# import pandas as pd
# import numpy as np
# import plotly.express as px
# import plotly.graph_objects as go
# from plotly.subplots import make_subplots

# def analyze_community_comprehensive(df):
#     df = df.copy()
    
#     # Calculate duration
#     df['duration_days'] = np.where(
#         df['end_date'].notna(),
#         (df['end_date'] - df['start_date']).dt.days,
#         np.nan
#     )
    
#     print("\n📊 BASIC DATA:")
#     print(f"Total records: {len(df)}")
#     ongoing = df['end_date'].isna().sum()
#     ended = df['end_date'].notna().sum()
#     print(f"Ongoing collaborations: {ongoing} ({ongoing/len(df)*100:.1f}%)")
#     print(f"Ended collaborations: {ended} ({ended/len(df)*100:.1f}%)")
    
#     # 1. TEMPORAL ANALYSIS
#     print("\n" + "=" * 60)
#     print("1. TEMPORAL ANALYSIS")
#     print("=" * 60)
    
#     starts_by_quarter = df['start_q_y'].value_counts().sort_index()
    
#     fig_temp = go.Figure()
#     fig_temp.add_trace(go.Bar(
#         x=starts_by_quarter.index.astype(str),
#         y=starts_by_quarter.values,
#         name='New incorporations',
#         marker_color='green',
#         text=starts_by_quarter.values,
#         textposition='auto'
#     ))
    
#     fig_temp.update_layout(
#         title='Incorporations per quarter',
#         xaxis_title='Quarter',
#         yaxis_title='Number of incorporations',
#         xaxis_tickangle=45
#     )
    
#     print(f"Quarter with most incorporations: {starts_by_quarter.idxmax()} ({starts_by_quarter.max()})")
#     print(f"Quarter with least incorporations: {starts_by_quarter.idxmin()} ({starts_by_quarter.min()})")
#     print(f"Average incorporations per quarter: {starts_by_quarter.mean():.1f}")
    
#     # 2. STARTS AND ENDS PER QUARTER
#     print("\n" + "=" * 60)
#     print("2. STARTS AND ENDS PER QUARTER")
#     print("=" * 60)
    
#     df_ended = df[df['end_date'].notna()].copy()
    
#     if not df_ended.empty:
#         ends_by_quarter = df_ended['end_q_y'].value_counts().sort_index()
#     else:
#         ends_by_quarter = pd.Series(dtype=int)
    
#     fig_flow_grouped = go.Figure()
    
#     quarters = sorted(set(list(starts_by_quarter.index.astype(str)) + 
#                          list(ends_by_quarter.index.astype(str))))
    
#     starts_values = [starts_by_quarter.get(pd.Period(q), 0) for q in quarters]
#     ends_values = [ends_by_quarter.get(pd.Period(q), 0) for q in quarters]
    
#     fig_flow_grouped.add_trace(go.Bar(
#         x=quarters,
#         y=starts_values,
#         name='Collaboration starts',
#         marker_color='green'
#     ))
    
#     if not df_ended.empty:
#         fig_flow_grouped.add_trace(go.Bar(
#             x=quarters,
#             y=ends_values,
#             name='Collaboration ends',
#             marker_color='red'
#         ))
    
#     fig_flow_grouped.update_layout(
#         title='Starts and ends per quarter',
#         xaxis_title='Quarter',
#         yaxis_title='Count',
#         barmode='group',
#         xaxis_tickangle=45
#     )

#     print(f"Total collaboration starts: {starts_by_quarter.sum()}")
#     print(f"Total collaboration ends: {ends_by_quarter.sum()}")
    
#     # 3. NET FLOW ANALYSIS
#     print("\n" + "=" * 60)
#     print("3. NET FLOW ANALYSIS")
#     print("=" * 60)
    
#     all_quarters = sorted(set(list(starts_by_quarter.index) + list(ends_by_quarter.index)))
#     net_change = []
#     for q in all_quarters:
#         starts = starts_by_quarter.get(q, 0)
#         ends = ends_by_quarter.get(q, 0)
#         net_change.append(starts - ends)
    
#     fig_net_flow = go.Figure()
#     fig_net_flow.add_trace(go.Bar(
#         x=[str(q) for q in all_quarters],
#         y=net_change,
#         name='Net flow',
#         marker_color=['green' if x >= 0 else 'red' for x in net_change]
#     ))
    
#     fig_net_flow.update_layout(
#         title='Net flow per quarter (Starts - Ends)',
#         xaxis_title='Quarter',
#         yaxis_title='Net flow',
#         xaxis_tickangle=45
#     )
    
#     total_starts = starts_by_quarter.sum()
#     total_ends = ends_by_quarter.sum()
#     current_active = total_starts - total_ends
    
#     print(f"Total starts: {total_starts}")
#     print(f"Total ends: {total_ends}")
#     print(f"Current active members: {current_active}")
#     print(f"Retention rate: {(1 - total_ends/total_starts)*100:.1f}%" if total_starts > 0 else "N/A")
    
#     # 4. COLLABORATION DURATION
#     print("\n" + "=" * 60)
#     print("4. COLLABORATION DURATION")
#     print("=" * 60)
    
#     if not df_ended.empty:
#         df_ended['duration_months'] = df_ended['duration_days'] / 30.44
        
#         fig_duration = px.histogram(
#             df_ended,
#             x='duration_months',
#             nbins=20,
#             title='Collaboration duration distribution (months)',
#             labels={'duration_months': 'Duration (months)', 'count': 'Count'},
#             color_discrete_sequence=['purple']
#         )
        
#         mean_duration = df_ended['duration_months'].mean()
#         fig_duration.add_vline(
#             x=mean_duration,
#             line_dash="dash",
#             line_color="red",
#             annotation_text=f"Average: {mean_duration:.1f} months"
#         )
        
#         print(f"Average duration: {df_ended['duration_months'].mean():.1f} months")
#         print(f"Median duration: {df_ended['duration_months'].median():.1f} months")
#         print(f"Minimum: {df_ended['duration_months'].min():.1f} months")
#         print(f"Maximum: {df_ended['duration_months'].max():.1f} months")
#         print(f"Ended collaborations analyzed: {len(df_ended)}")
#     else:
#         fig_duration = go.Figure()
#         fig_duration.update_layout(
#             title='No ended collaborations',
#             xaxis_title='Duration (months)',
#             yaxis_title='Frequency'
#         )
#         print("No ended collaborations to analyze")
    
#     # 5. ROLE DISTRIBUTION
#     print("\n" + "=" * 60)
#     print("5. ROLE DISTRIBUTION")
#     print("=" * 60)
    
#     roles = df['role'].str.split('|').explode().str.strip()
#     role_counts = roles.value_counts()
    
#     fig_roles = make_subplots(
#         rows=1, cols=2,
#         specs=[[{"type": "pie"}, {"type": "bar"}]],
#         subplot_titles=('Distribution by role', 'Count by role')
#     )
    
#     fig_roles.add_trace(
#         go.Pie(
#             labels=role_counts.index,
#             values=role_counts.values,
#             hole=0.3,
#             showlegend=False,
#             textinfo='percent+label'
#         ),
#         row=1, col=1
#     )
    
#     fig_roles.add_trace(
#         go.Bar(
#             x=role_counts.index,
#             y=role_counts.values,
#             marker_color='#ff4d63',
#             showlegend=False,
#             text=role_counts.values,
#             textposition='auto'
#         ),
#         row=1, col=2
#     )
    
#     fig_roles.update_layout(
#         title_text='Role Distribution',
#         showlegend=False,
#         height=500
#     )
    
#     fig_roles.update_xaxes(tickangle=45, row=1, col=2)
    
#     print(f"Unique roles: {len(role_counts)}")
#     print("\nRole distribution:")
#     for role, count in role_counts.items():
#         percentage = (count / len(df)) * 100
#         print(f"  - {role}: {count} ({percentage:.1f}%)")
    
#     # 6. COMMUNITY FLOW (STARTS, ENDS, NET)
#     print("\n" + "=" * 60)
#     print("6. COMMUNITY FLOW - COMBINED")
#     print("=" * 60)
    
#     all_quarters = sorted(set(list(starts_by_quarter.index) + list(ends_by_quarter.index)))
    
#     starts_data = [starts_by_quarter.get(q, 0) for q in all_quarters]
#     ends_data = [ends_by_quarter.get(q, 0) for q in all_quarters]
#     net_data = [s - e for s, e in zip(starts_data, ends_data)]
    
#     quarters_str = [str(q) for q in all_quarters]
    
#     fig_flow_combined = go.Figure()
    
#     fig_flow_combined.add_trace(go.Bar(
#         x=quarters_str,
#         y=starts_data,
#         name='Starts',
#         marker_color='green'
#     ))
    
#     if not df_ended.empty:
#         fig_flow_combined.add_trace(go.Bar(
#             x=quarters_str,
#             y=ends_data,
#             name='Ends',
#             marker_color='red'
#         ))
    
#     fig_flow_combined.add_trace(go.Scatter(
#         x=quarters_str,
#         y=net_data,
#         mode='lines+markers',
#         name='Net flow',
#         line=dict(color='blue', width=3),
#         marker=dict(size=8, symbol='diamond')
#     ))
    
#     fig_flow_combined.update_layout(
#         title='Starts, ends and net flow per quarter',
#         xaxis_title='Quarter',
#         yaxis_title='Count',
#         barmode='group',
#         xaxis_tickangle=45
#     )
    
#     # 7. DEMOGRAPHIC ANALYSIS
#     print("\n" + "=" * 60)
#     print("7. DEMOGRAPHIC ANALYSIS")
#     print("=" * 60)
    
#     fig_demo = None
#     demo_traces = []
#     demo_titles = []
    
#     # Check for available demographic columns
#     demographic_data = False
    
#     if 'gender' in df.columns and not df['gender'].isna().all():
#         gender_counts = df['gender'].value_counts()
#         demo_traces.append(
#             go.Bar(x=gender_counts.index, y=gender_counts.values, marker_color='lightcoral')
#         )
#         demo_titles.append('Gender distribution')
#         print(f"\nGender distribution:")
#         for gender, count in gender_counts.items():
#             percentage = (count / len(df)) * 100
#             print(f"  - {gender}: {count} ({percentage:.1f}%)")
#         demographic_data = True
    
#     # Check both possible column names for country
#     country_col = None
#     for col in ['country_(from_country)', 'country']:
#         if col in df.columns and not df[col].isna().all():
#             country_col = col
#             break
    
#     if country_col:
#         country_counts = df[country_col].value_counts().head(10)
#         demo_traces.append(
#             go.Bar(x=country_counts.index, y=country_counts.values, marker_color='lightblue')
#         )
#         demo_titles.append('Top 10 countries')
#         print(f"\nTop 10 countries:")
#         for country, count in country_counts.items():
#             percentage = (count / len(df)) * 100
#             print(f"  - {country}: {count} ({percentage:.1f}%)")
#         demographic_data = True
    
#     # Check both possible column names for organization
#     org_col = None
#     for col in ['name_(from_org)', 'organisation', 'organization']:
#         if col in df.columns and not df[col].isna().all():
#             org_col = col
#             break
    
#     if org_col:
#         org_counts = df[org_col].value_counts().head(10)
#         demo_traces.append(
#             go.Bar(x=org_counts.index, y=org_counts.values, marker_color='lightgreen')
#         )
#         demo_titles.append('Top 10 organizations')
#         print(f"\nTop 10 organizations:")
#         for org, count in org_counts.items():
#             percentage = (count / len(df)) * 100
#             print(f"  - {org}: {count} ({percentage:.1f}%)")
#         demographic_data = True
    
#     if demographic_data and demo_traces:
#         fig_demo = make_subplots(
#             rows=1, cols=len(demo_traces),
#             subplot_titles=demo_titles
#         )
        
#         for i, trace in enumerate(demo_traces, 1):
#             fig_demo.add_trace(trace, row=1, col=i)
#             fig_demo.update_xaxes(tickangle=45, row=1, col=i)
        
#         fig_demo.update_layout(height=400, showlegend=False)
#     else:
#         fig_demo = go.Figure()
#         fig_demo.update_layout(
#             title='No demographic data',
#             annotations=[dict(text="No demographic data available", x=0.5, y=0.5, showarrow=False)]
#         )
#         print("No demographic data available")
    
#     # 8. STATISTICS SUMMARY
#     print("\n" + "=" * 60)
#     print("COMMUNITY STATISTICS SUMMARY")
#     print("=" * 60)
    
#     stats_summary = {
#         'Total records': len(df),
#         'Total starts': total_starts,
#         'Total ends': total_ends,
#         'Current active members': current_active,
#         'Retention rate': f"{(1 - total_ends/total_starts)*100:.1f}%" if total_starts > 0 else "N/A",
#         'Ongoing collaborations': ongoing,
#         'First start date': df['start_date'].min().strftime('%Y-%m-%d') if not df['start_date'].isna().all() else "N/A",
#         'Last start date': df['start_date'].max().strftime('%Y-%m-%d') if not df['start_date'].isna().all() else "N/A",
#         'Unique roles': len(role_counts),
#         'Countries represented': df[country_col].nunique() if country_col else 'N/A',
#         'Organizations': df[org_col].nunique() if org_col else 'N/A'
#     }
    
#     for key, value in stats_summary.items():
#         print(f"{key}: {value}")
    
#     # Return all figures
#     return fig_temp, fig_flow_grouped, fig_net_flow, fig_duration, fig_roles, fig_flow_combined, fig_demo, stats_summary


# ### GRANTS ANALYSIS

# def status_summary_analysis(df, show_amounts=True):
#     """
#     Analyzes and visualizes grant status summary.

#     Args:
#         df (pd.DataFrame): DataFrame with grant status and financial data.
#         show_amounts (bool): If True, displays absolute monetary values in text
#                              and prints the summary table. If False, only shows
#                              plots and percentages.
#     """
#     print("GRANTS STATUS SUMMARY")

#     status_summary = df.groupby('status_category').agg(
#         count=('airtable_id', 'count'),
#         total_requested=('total_amount', 'sum'),
#         total_ersilia_requested=('ersilia_amount', 'sum'),
#         avg_total_amount=('total_amount', 'mean'),
#         avg_ersilia_amount=('ersilia_amount', 'mean')
#     ).round(2)

#     total_count = status_summary['count'].sum()
#     total_requested = status_summary['total_requested'].sum()
#     total_ersilia_requested = status_summary['total_ersilia_requested'].sum()

#     status_summary['pct_count'] = (status_summary['count'] / total_count * 100).round(1) if total_count > 0 else 0
#     status_summary['pct_total_amount'] = (status_summary['total_requested'] / total_requested * 100).round(1) if total_requested > 0 else 0
#     status_summary['pct_ersilia_amount'] = (status_summary['total_ersilia_requested'] / total_ersilia_requested * 100).round(1) if total_ersilia_requested > 0 else 0

#     if show_amounts:
#         print(status_summary)
#     else:
#         print("Monetary values in the summary table are hidden.")
#         print(status_summary[['count', 'pct_count', 'pct_total_amount', 'pct_ersilia_amount']])


#     fig4 = make_subplots(
#         rows=2, cols=2,
#         subplot_titles=('Count of Applications', 'Total Amount Requested',
#                         'Total Ersilia Amount Requested', 'Average Amounts'),
#         specs=[[{'type': 'domain'}, {'type': 'domain'}],
#                [{'type': 'bar'}, {'type': 'bar'}]]
#     )

#     fig4.add_trace(
#         go.Pie(
#             labels=status_summary.index,
#             values=status_summary['count'],
#             hole=0.3,
#             marker_colors=['#2E8B57', '#FFA500', '#DC143C'],
#             textinfo='percent',
#             name='Count'
#         ),
#         row=1, col=1
#     )

#     fig4.add_trace(
#         go.Pie(
#             labels=status_summary.index,
#             values=status_summary['total_ersilia_requested'],
#             hole=0.3,
#             marker_colors=['#2E8B57', '#FFA500', '#DC143C'],
#             textinfo='percent',
#             name='Total Ersilia Amount'
#         ),
#         row=1, col=2
#     )

#     # Bar charts for financial metrics
#     bar_text_ersilia = status_summary['total_ersilia_requested'].apply(lambda x: f'{x:,.0f}€') if show_amounts else None
#     fig4.add_trace(
#         go.Bar(
#             x=status_summary.index,
#             y=status_summary['total_ersilia_requested'],
#             name='Ersilia Amount',
#             marker_color='#4682B4',
#             text=bar_text_ersilia,
#             textposition='auto'
#         ),
#         row=2, col=1
#     )

#     # Conditionally display text for average amounts
#     bar_text_avg_total = status_summary['avg_total_amount'].apply(lambda x: f'{x:,.0f}€') if show_amounts else None
#     bar_text_avg_ersilia = status_summary['avg_ersilia_amount'].apply(lambda x: f'{x:,.0f}€') if show_amounts else None
    
#     fig4.add_trace(
#         go.Bar(
#             x=status_summary.index,
#             y=status_summary['avg_total_amount'],
#             name='Avg Total',
#             marker_color='#2E8B57',
#             text=bar_text_avg_total,
#             textposition='auto'
#         ),
#         row=2, col=2
#     )

#     fig4.add_trace(
#         go.Bar(
#             x=status_summary.index,
#             y=status_summary['avg_ersilia_amount'],
#             name='Avg Ersilia',
#             marker_color='#FFA500',
#             text=bar_text_avg_ersilia,
#             textposition='auto'
#         ),
#         row=2, col=2
#     )

#     fig4.update_layout(
#         title_text='Comprehensive Grant Status Analysis',
#         template='plotly_white',
#         height=800,
#         showlegend=True,
#         barmode='group',
#         legend=dict(
#             orientation="h",
#             yanchor="bottom",
#             y=-0.1,
#             xanchor="center",
#             x=0.5
#         )
#     )
#     fig4.show()

#     financial_data = status_summary[['total_requested', 'total_ersilia_requested',
#                                      'avg_total_amount', 'avg_ersilia_amount']].T

#     # Conditionally display text on the heatmap
#     heatmap_text = financial_data.map(lambda x: f'{x:,.0f}€') if show_amounts else None
#     heatmap_texttemplate = '%{text}' if show_amounts else None
    
#     fig6 = go.Figure(data=go.Heatmap(
#         z=financial_data.values,
#         x=financial_data.columns,
#         y=financial_data.index,
#         text=heatmap_text,
#         texttemplate=heatmap_texttemplate,
#         textfont={"size": 12},
#         colorscale='Viridis',
#         showscale=True,
#         hoverongaps=False,
#         hovertemplate='<b>%{y}</b><br>' +
#                       'Status: %{x}<br>' +
#                       'Amount: %{z:,.0f}€<extra></extra>'
#     ))

#     fig6.update_layout(
#         title='Financial Metrics Heatmap by Status',
#         xaxis_title='Status Category',
#         yaxis_title='Financial Metric',
#         template='plotly_white',
#         height=400
#     )

#     fig6.show()

# def format_amount(amount, include_symbol=True):
#     """Format amount for display"""
#     if pd.isna(amount):
#         return ""
#     if abs(amount) >= 1_000_000:
#         return f"${amount/1_000_000:,.1f}M" if include_symbol else f"{amount/1_000_000:,.1f}M"
#     elif abs(amount) >= 1_000:
#         return f"${amount/1_000:,.0f}K" if include_symbol else f"{amount/1_000:,.0f}K"
#     else:
#         return f"${amount:,.0f}" if include_symbol else f"{amount:,.0f}"
    

# def create_bubble_chart(summary, show_amounts=True, top_n=15):
#     """Create bubble chart visualization"""
#     top_orgs = summary.head(min(top_n, len(summary)))
    
#     fig = go.Figure()
    
#     fig.add_trace(go.Scatter(
#         x=top_orgs['num_grants'],
#         y=top_orgs['total_ersilia_amount'],
#         mode='markers',
#         marker=dict(
#             size=top_orgs['total_ersilia_amount'] / top_orgs['total_ersilia_amount'].max() * 100 + 10,
#             color=top_orgs['overall_percentage'],
#             colorscale='Viridis',
#             showscale=True,
#             colorbar=dict(title="% Ersilia"),
#             line=dict(width=1, color='DarkSlateGrey')
#         ),
#         text=top_orgs.index,
#         customdata=top_orgs['total_ersilia_amount'].apply(lambda x: format_amount(x)),
#         hovertemplate='<b>%{text}</b><br>Number of Grants: %{x}<br>Ersilia Amount: %{customdata}<br>' +
#                       f'% Ersilia: %{{marker.color:.1f}}%<br>' +
#                       '<extra></extra>'
#     ))
    
#     if show_amounts:
#         fig.add_trace(go.Scatter(
#             x=top_orgs['num_grants'],
#             y=top_orgs['total_ersilia_amount'] * 1.05,
#             mode='text',
#             text=top_orgs.index,
#             textposition='top center',
#             showlegend=False,
#             hoverinfo='skip'
#         ))
    
#     fig.update_layout(
#         title='Top Organizations: Grant Count vs Ersilia Funding',
#         xaxis_title='Number of Grants',
#         yaxis_title='Ersilia Amount (€)',
#         template='plotly_white',
#         height=500,
#         showlegend=False
#     )
    
#     return fig