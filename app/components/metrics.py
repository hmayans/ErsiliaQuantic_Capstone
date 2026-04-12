"""
Reusable metric components.
"""
import streamlit as st
import pandas as pd


def display_overview_metrics(df_projects, df_pubs, df_repos):
    """Display overview metrics in columns"""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="Total Projects",
            value=len(df_projects),
            delta=f"{len(df_projects[df_projects['status'] == 'In progress'])} active"
        )
    
    with col2:
        completed_projects = len(df_projects[df_projects['status'] == 'Done'])
        completion_rate = (completed_projects / len(df_projects)) * 100 if len(df_projects) > 0 else 0
        st.metric(
            label="Completion Rate",
            value=f"{completion_rate:.1f}%"
        )
    
    with col3:
        avg_duration = df_projects['duration_days'].mean() if 'duration_days' in df_projects.columns else 0
        st.metric(
            label="Avg Project Duration",
            value=f"{avg_duration:.1f} days" if not pd.isna(avg_duration) else "N/A"
        )
    
    with col4:
        st.metric(
            label="Total Publications",
            value=len(df_pubs),
            delta=f"{df_pubs['citations'].sum():.0f} citations"
        )
    
    with col5:
        st.metric(
            label="Total Repositories",
            value=len(df_repos)
        )


def display_project_metrics(df_projects):
    """Display project-specific metrics"""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if 'duration_days' in df_projects.columns:
            avg_duration = df_projects['duration_days'].mean()
            st.metric("Average Project Duration", f"{avg_duration:.1f} days")
    
    with col2:
        st.metric("Active Projects", len(df_projects[df_projects['status'] == 'In progress']))
    
    with col3:
        completed = len(df_projects[df_projects['status'] == 'Done'])
        st.metric("Completed Projects", completed)


def display_repo_metrics(df_repos):
    """Display repository metrics"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Repositories", len(df_repos))
    
    with col2:
        total_stars = df_repos['stars'].sum() if 'stars' in df_repos.columns else 0
        st.metric("Total Stars", f"{total_stars:,}")
    
    with col3:
        total_forks = df_repos['forks'].sum() if 'forks' in df_repos.columns else 0
        st.metric("Total Forks", f"{total_forks:,}")
    
    with col4:
        avg_commits = df_repos['total_commits'].mean() if 'total_commits' in df_repos.columns else 0
        st.metric("Avg Commits per Repo", f"{avg_commits:.1f}")


def display_community_metrics(community_metrics):
    """Display community metrics"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_members = community_metrics['total_members']
        st.metric("Total Members", total_members)
    
    with col2:
        active_members = community_metrics['active_members']
        active_percentage = (active_members / total_members) * 100
        st.metric("Active Members", active_members, f"{active_percentage:.1f}%")
    
    with col3:
        ended_members = total_members - active_members
        ended_percentage = (ended_members / total_members) * 100
        st.metric("Ended Collaborations", ended_members, f"{ended_percentage:.1f}%")
    
    with col4:
        unique_roles = community_metrics['unique_roles']
        st.metric("Unique Roles", unique_roles)