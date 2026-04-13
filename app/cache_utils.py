"""
Cache utilities for Streamlit app.
All data loading and computation functions are cached here.
"""
import os
import pandas as pd
import streamlit as st
from pathlib import Path

import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
scripts_dir = os.path.abspath(os.path.join(current_dir, '..', 'scripts'))
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)

import utils

import csv
import re
from pyairtable import Api as AirtableApi

EXCLUDE_TABLE_SLUGS = {"news", "videos"}


def _slugify(value: str) -> str:
    if not value:
        return ""
    value = value.strip().lower()
    value = re.sub(r"[^\w]+", "-", value)
    value = re.sub(r"-{2,}", "-", value)
    return value.strip("-")


def _read_table_list(csv_path):
    tables = []
    with open(csv_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            base_id = (row.get("base_id") or row.get("base") or "").strip()
            table_id = (row.get("table_id") or row.get("table") or "").strip()
            table_name = (row.get("table") or row.get("table_name") or row.get("name") or "").strip()
            if not base_id or not table_id:
                continue
            tables.append({"base_id": base_id, "table_id": table_id, "table_name": table_name})
    return tables



# ============================================
# CACHE FOR AIRTABLE DATA
# ============================================

@st.cache_data(ttl=3600, show_spinner="Loading Airtable data...")
def load_airtable_data_cached(path):
    """Load and process Airtable data with cache"""
    airtable_data = utils.generate_df_from_airtable(path)
    
    # Process lists to strings
    for table_name, df in airtable_data.items():
        processed_df, list_cols = utils.lists_to_strings(df, cols=None, separator=" | ")
        airtable_data[table_name] = processed_df
    
    return airtable_data


@st.cache_data(ttl=3600, show_spinner="Fetching Airtable data via API...")
def load_airtable_from_api_cached(api_key, tables_csv_path):
    """
    Fetch all Airtable tables directly via the API and return as a dict of DataFrames.
    Data is kept in Streamlit cache — no CSV files are written to disk.
    Tables in EXCLUDE_TABLE_SLUGS (news, videos) are skipped.
    """
    airtable_api = AirtableApi(api_key)
    tables = _read_table_list(tables_csv_path)
    airtable_data = {}

    for t in tables:
        if _slugify(t["table_name"]) in EXCLUDE_TABLE_SLUGS:
            continue
        table_obj = airtable_api.table(t["base_id"], t["table_id"])
        try:
            records = table_obj.all()
        except Exception as e:
            st.warning(f"Could not fetch table '{t['table_name']}' ({t['table_id']}): {e}")
            continue

        all_keys = set()
        for r in records:
            all_keys.update(r.get("fields", {}).keys())

        rows = []
        for r in records:
            row = {"airtable_id": r.get("id", "")}
            fields = r.get("fields", {})
            for k in all_keys:
                row[k] = fields.get(k, "")
            rows.append(row)

        df = pd.DataFrame(rows)
        df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

        # Normalise list-type columns to pipe-separated strings
        df, _ = utils.lists_to_strings(df, cols=None, separator=" | ")

        table_key = _slugify(t["table_name"]) or _slugify(t["table_id"])
        table_key = table_key.replace("-", "_")
        airtable_data[table_key] = df

    return airtable_data


# ============================================
# CACHE FOR REPOSITORY DATA
# ============================================

@st.cache_data(show_spinner="Loading repository data...")
def load_repos_data_cached(csv_path, github_token=None, airtable_repos=None):
    """
    Load repository data, prioritize CSV if exists.
    Check if creation_date column already exists.
    """
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        if 'creation_date' in df.columns:
            df['creation_date'] = pd.to_datetime(df['creation_date'], errors='coerce')
        return df
    
    if airtable_repos is not None:
        if 'creation_date' in airtable_repos.columns:
            st.info("✅ Repository creation dates already present in Airtable data")
            return airtable_repos
        
        # start_date column already present in Airtable data — GitHub fetch not needed
        # if github_token:
        #     st.info("🔄 Fetching repository creation dates from GitHub API...")
        #     df = utils.fetch_repo_creation_dates(
        #         airtable_repos,
        #         github_token=github_token
        #     )
        #     os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        #     df.to_csv(csv_path, index=False)
        #     st.success(f"✅ Repository data saved to CSV: {csv_path}")
        #     return df
        # else:
        #     st.warning("⚠️ GitHub token not provided. Repository creation dates will not be fetched.")
        #     return airtable_repos
        return airtable_repos
    
    return airtable_repos


# ============================================
# CACHE FOR DATE PROCESSING
# ============================================

@st.cache_data
def process_date_columns_cached(df, table_name):
    """Process date columns with cache"""
    return utils.date_columns(df)


# ============================================
# CACHE FOR PUBLICATION CALCULATIONS
# ============================================

@st.cache_data
def calculate_journal_impact_cached(df_pubs):
    """Calculate journal impact scores"""
    df = df_pubs.copy()
    df['citations'] = pd.to_numeric(df['citations'], errors='coerce').fillna(0)
    
    journal_stats = df.groupby('journal').agg(
        total_citations=('citations', 'sum'),
        article_count=('title', 'count'),
        average_citations=('citations', 'mean')
    ).round(2)
    
    return journal_stats.sort_values(by='average_citations', ascending=False)


@st.cache_data
def calculate_publication_relevance_cached(df_pubs, w_citations, w_senior, w_african, w_research):
    """Calculate relevance scores with given weights"""
    df = df_pubs.copy()
    df['citations'] = pd.to_numeric(df['citations'], errors='coerce').fillna(0)
    
    YES_VALUES = {'yes', 'true', '1'}
    df['is_senior'] = df['senior'].str.lower().str.strip().isin(YES_VALUES).fillna(False).astype(int)
    df['is_african_collaboration'] = df['african_collaboration'].str.lower().str.strip().isin(YES_VALUES).fillna(False).astype(int)
    df['is_research'] = df['type'].str.lower().str.strip().isin({'research'}).fillna(False).astype(int)
    
    df['citations_percentile'] = df['citations'].rank(pct=True).round(2)
    
    df['relevance_score'] = (
        df['citations_percentile'] * w_citations +
        df['is_senior'] * w_senior +
        df['is_african_collaboration'] * w_african +
        df['is_research'] * w_research
    ).round(2)
    
    return df


# ============================================
# CACHE FOR REPOSITORY METRICS
# ============================================

@st.cache_data
def calculate_repo_timeline_cached(df_repos):
    """Calculate repository timeline data"""
    if 'creation_date' not in df_repos.columns:
        return None
    
    df = df_repos.copy()
    df['creation_date'] = pd.to_datetime(df['creation_date'], errors='coerce')
    df = df.dropna(subset=['creation_date'])
    df['start_period'] = df['creation_date'].dt.to_period('Q')
    df['start_year'] = df['creation_date'].dt.year
    period_counts = df['start_period'].value_counts().sort_index()
    
    repos_with_dates = df.sort_values('creation_date')
    repos_with_dates['cumulative'] = range(1, len(repos_with_dates) + 1)
    
    return {
        'period_counts': period_counts,
        'repos_with_dates': repos_with_dates
    }


@st.cache_data
def calculate_contributor_stats_cached(df_repos):
    """Calculate contributor statistics"""
    if 'contributor_names' not in df_repos.columns:
        return None
    
    contrib_name = df_repos['contributor_names'].str.split(',').explode().str.strip()
    contrib_name = contrib_name[contrib_name.notna()]
    contrib_counts = contrib_name.value_counts()
    
    return {
        'contrib_name': contrib_name,
        'contrib_counts': contrib_counts,
        'unique_contributors': len(contrib_counts),
        'avg_per_repo': len(contrib_name)/len(df_repos) if len(df_repos) > 0 else 0
    }


# ============================================
# CACHE FOR COMMUNITY METRICS
# ============================================

@st.cache_data
def calculate_community_metrics_cached(df_community):
    """Calculate all community metrics"""
    df = df_community.copy()
    df['duration_days'] = (df['end_date'].fillna(pd.Timestamp.now()) - df['start_date']).dt.days
    
    starts_by_quarter = df['start_q_y'].value_counts().sort_index()
    roles = df['role'].str.split('|').explode().str.strip()
    role_counts = roles.value_counts()
    
    df_ended = df[df['end_date'].notna()].copy()
    if not df_ended.empty:
        df_ended['duration_months'] = df_ended['duration_days'] / 30.44
        ends_by_quarter = df_ended['end_q_y'].value_counts().sort_index()
    else:
        ends_by_quarter = pd.Series(dtype=int)
        df_ended = pd.DataFrame()
    
    return {
        'df': df,
        'df_ended': df_ended,
        'starts_by_quarter': starts_by_quarter,
        'ends_by_quarter': ends_by_quarter,
        'role_counts': role_counts,
        'total_members': len(df),
        'active_members': df['end_date'].isna().sum(),
        'unique_roles': len(role_counts)
    }


# ============================================
# CACHE FOR PROJECT TIMELINE FIGURE
# ============================================

@st.cache_data
def create_timeline_figure_cached(df_projects_sorted, color_map, today_date):
    """Create timeline figure with cache"""
    import plotly.express as px
    
    fig = px.timeline(
        df_projects_sorted,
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
        categoryarray=df_projects_sorted['name'].tolist()
    )
    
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