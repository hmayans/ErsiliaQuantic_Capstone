"""
Community Analysis section of the Streamlit app.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
from components.download_buttons import download_csv_button, download_html_button, download_text_button


def show(df_community, community_metrics):
    """Display comprehensive community analysis section"""
    st.markdown('<h2 class="sub-header">Comprehensive Community Analysis</h2>', unsafe_allow_html=True)
    
    # Get cached metrics
    df = community_metrics['df']
    df_ended = community_metrics['df_ended']
    starts_by_quarter = community_metrics['starts_by_quarter']
    ends_by_quarter = community_metrics['ends_by_quarter']
    role_counts = community_metrics['role_counts']
    
    # Basic metrics
    st.markdown("### 📊 Basic Metrics")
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
    
    # Tabs for different analyses
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📅 Temporal Analysis", 
        "⏳ Duration Analysis", 
        "👔 Role Distribution", 
        "📈 Community Flow", 
        "🌍 Demographic Analysis", 
        "📊 Complete Dashboard"
    ])
    
    with tab1:
        _show_temporal_analysis(starts_by_quarter)
    
    with tab2:
        _show_duration_analysis(df_ended)
    
    with tab3:
        _show_role_distribution(role_counts, df)
    
    with tab4:
        _show_community_flow(starts_by_quarter, ends_by_quarter, df_ended)
    
    with tab5:
        _show_demographic_analysis(df)
    
    with tab6:
        _show_complete_dashboard(df, df_ended, starts_by_quarter, ends_by_quarter, role_counts)
    
    # Summary statistics
    _show_summary_statistics(df, df_ended, starts_by_quarter, role_counts)


# ============================================
# HELPER FUNCTIONS FOR EACH TAB
# ============================================

def _show_temporal_analysis(starts_by_quarter):
    """Tab 1: Temporal Analysis"""
    st.markdown("#### 📅 Temporal Analysis - Quarterly Incorporations")
    
    fig_temp = go.Figure()
    fig_temp.add_trace(go.Bar(
        x=starts_by_quarter.index.astype(str),
        y=starts_by_quarter.values,
        name='New Incorporations',
        marker_color='green',
        text=starts_by_quarter.values,
        textposition='auto'
    ))
    
    fig_temp.update_layout(
        title='Quarterly Incorporations',
        xaxis_title='Quarter',
        yaxis_title='Number of Incorporations',
        xaxis_tickangle=45,
        height=400
    )
    
    st.plotly_chart(fig_temp, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            "Quarter with Most Incorporations", 
            f"{starts_by_quarter.idxmax()}", 
            f"{starts_by_quarter.max()} incorporations"
        )
    with col2:
        st.metric("Average per Quarter", f"{starts_by_quarter.mean():.1f}")
    
    with st.expander("View Quarterly Data"):
        quarterly_df = pd.DataFrame({
            'Quarter': starts_by_quarter.index.astype(str),
            'Incorporations': starts_by_quarter.values
        })
        st.dataframe(quarterly_df, use_container_width=True)
        download_csv_button(quarterly_df, "ersilia_quarterly_incorporations.csv", "📥 Download Quarterly Data")


def _show_duration_analysis(df_ended):
    """Tab 2: Duration Analysis"""
    st.markdown("#### ⏳ Collaboration Duration Analysis")
    
    if not df_ended.empty:
        fig_duration = px.histogram(
            df_ended,
            x='duration_months',
            nbins=20,
            title='Collaboration Duration Distribution (months)',
            labels={'duration_months': 'Duration (months)', 'count': 'Number of Collaborations'},
            color_discrete_sequence=['purple']
        )
        
        mean_duration = df_ended['duration_months'].mean()
        fig_duration.add_vline(
            x=mean_duration,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Mean: {mean_duration:.1f} months",
            annotation_position="top right"
        )
        
        st.plotly_chart(fig_duration, use_container_width=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Mean Duration", f"{df_ended['duration_months'].mean():.1f} months")
        with col2:
            st.metric("Median Duration", f"{df_ended['duration_months'].median():.1f} months")
        with col3:
            st.metric("Min Duration", f"{df_ended['duration_months'].min():.1f} months")
        with col4:
            st.metric("Max Duration", f"{df_ended['duration_months'].max():.1f} months")
        
        with st.expander("View Duration Statistics Details"):
            st.write(f"Analyzed Collaborations: {len(df_ended)}")
            st.write(df_ended['duration_months'].describe())
            
            duration_stats = df_ended[['duration_days', 'duration_months']].describe().to_csv()
            download_csv_button(duration_stats, "ersilia_duration_stats.csv", "📥 Download Duration Statistics")
    else:
        st.info("No ended collaborations to analyze")
        
        fig_duration = go.Figure()
        fig_duration.update_layout(
            title='No Ended Collaborations',
            xaxis_title='Duration (months)',
            yaxis_title='Frequency',
            height=400
        )
        st.plotly_chart(fig_duration, use_container_width=True)


def _show_role_distribution(role_counts, df):
    """Tab 3: Role Distribution"""
    st.markdown("#### 👔 Role Distribution Analysis")
    
    fig_roles = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "pie"}, {"type": "bar"}]],
        subplot_titles=('Role Distribution', 'Count by Role')
    )
    
    # Pie chart
    fig_roles.add_trace(
        go.Pie(
            labels=role_counts.index,
            values=role_counts.values,
            hole=0.3,
            showlegend=False,  
            textinfo='percent+label',
            textposition='outside',
            textfont=dict(size=10)
        ),
        row=1, col=1
    )
    
    # Bar chart
    fig_roles.add_trace(
        go.Bar(
            x=role_counts.index,
            y=role_counts.values,
            name="Roles",
            marker_color='#ff4d63',
            text=role_counts.values,
            textposition='auto',
            textfont=dict(size=10)
        ),
        row=1, col=2
    )
    
    fig_roles.update_layout(
        title_text='Role Distribution',
        showlegend=True,
        height=500
    )
    fig_roles.update_xaxes(tickangle=45, row=1, col=2)
    
    st.plotly_chart(fig_roles, use_container_width=True)
    
    st.markdown("##### 📋 Role Distribution Summary")
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Unique Roles", len(role_counts))
    with col2:
        top_role = role_counts.index[0]
        top_count = role_counts.values[0]
        st.metric("Most Common Role", top_role, f"{top_count} members")
    
    with st.expander("View Detailed Role Distribution"):
        role_df = pd.DataFrame({
            'Role': role_counts.index,
            'Count': role_counts.values,
            'Percentage': (role_counts.values / len(df) * 100).round(1)
        })
        st.dataframe(role_df, use_container_width=True)
        download_csv_button(role_df, "ersilia_role_distribution.csv", "📥 Download Role Distribution")


def _show_community_flow(starts_by_quarter, ends_by_quarter, df_ended):
    """Tab 4: Community Flow Analysis"""
    st.markdown("#### 📈 Community Flow Analysis")
    
    all_quarters = sorted(set(list(starts_by_quarter.index) + list(ends_by_quarter.index)))
    starts_data = [starts_by_quarter.get(q, 0) for q in all_quarters]
    ends_data = [ends_by_quarter.get(q, 0) for q in all_quarters]
    net_data = [s - e for s, e in zip(starts_data, ends_data)]
    quarters_str = [str(q) for q in all_quarters]
    
    fig_flow = go.Figure()
    
    fig_flow.add_trace(go.Bar(
        x=quarters_str,
        y=starts_data,
        name='Collaboration Starts',
        marker_color='green',
        opacity=0.7
    ))
    
    if not df_ended.empty:
        fig_flow.add_trace(go.Bar(
            x=quarters_str,
            y=ends_data,
            name='Collaboration Ends',
            marker_color='red',
            opacity=0.7
        ))
    
    fig_flow.add_trace(go.Scatter(
        x=quarters_str,
        y=net_data,
        mode='lines+markers',
        name='Net Flow',
        line=dict(color='blue', width=3),
        marker=dict(size=8, symbol='diamond')
    ))
    
    fig_flow.update_layout(
        title='Community Flow: Starts, Ends and Net Flow by Quarter',
        xaxis_title='Quarter',
        yaxis_title='Number',
        barmode='group',
        hovermode='x unified',
        xaxis_tickangle=45,
        height=500
    )
    
    st.plotly_chart(fig_flow, use_container_width=True)
    
    total_incorporations = sum(starts_data)
    total_ends = sum(ends_data)
    current_active = total_incorporations - total_ends
    retention_rate = (1 - total_ends/total_incorporations)*100 if total_incorporations > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Starts", total_incorporations)
    with col2:
        st.metric("Total Ends", total_ends)
    with col3:
        st.metric("Current Active", current_active)
    with col4:
        st.metric("Retention Rate", f"{retention_rate:.1f}%")
    
    flow_df = pd.DataFrame({
        'Quarter': quarters_str,
        'Starts': starts_data,
        'Ends': ends_data,
        'Net Flow': net_data
    })
    download_csv_button(flow_df, "ersilia_community_flow.csv", "📥 Download Flow Data")


def _show_demographic_analysis(df):
    """Tab 5: Demographic Analysis"""
    st.markdown("#### 🌍 Demographic Analysis")
    
    demo_traces = []
    demo_titles = []
    
    # Gender
    if 'gender' in df.columns and not df['gender'].isna().all():
        gender_counts = df['gender'].value_counts()
        demo_traces.append(
            go.Bar(
                x=gender_counts.index, 
                y=gender_counts.values, 
                name='Gender', 
                marker_color='lightcoral'
            )
        )
        demo_titles.append('Gender Distribution')
    
    # Country
    country_col = None
    for col in ['country_(from_country)', 'country']:
        if col in df.columns and not df[col].isna().all():
            country_col = col
            break
    
    if country_col:
        country_counts = df[country_col].value_counts().head(10)
        demo_traces.append(
            go.Bar(
                x=country_counts.index, 
                y=country_counts.values, 
                name='Country', 
                marker_color='lightblue'
            )
        )
        demo_titles.append('Top 10 Countries')
    
    # Organization
    org_col = None
    for col in ['name_(from_org)', 'organisation', 'organization']:
        if col in df.columns and not df[col].isna().all():
            org_col = col
            break
    
    if org_col:
        org_counts = df[org_col].value_counts().head(10)
        demo_traces.append(
            go.Bar(
                x=org_counts.index, 
                y=org_counts.values, 
                name='Organization', 
                marker_color='lightgreen'
            )
        )
        demo_titles.append('Top 10 Organizations')
    
    if demo_traces:
        fig_demo = make_subplots(
            rows=1, cols=len(demo_traces),
            subplot_titles=demo_titles
        )
        
        for i, trace in enumerate(demo_traces, 1):
            fig_demo.add_trace(trace, row=1, col=i)
            fig_demo.update_xaxes(tickangle=45, row=1, col=i)
        
        fig_demo.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_demo, use_container_width=True)
        
        # Demographic metrics
        st.markdown("##### 📊 Demographic Metrics")
        demo_cols = st.columns(min(3, len(demo_traces)))
        
        for idx, (trace, title) in enumerate(zip(demo_traces, demo_titles)):
            if idx < len(demo_cols):
                with demo_cols[idx]:
                    if title == 'Gender Distribution':
                        unique_values = len(df['gender'].dropna().unique())
                        st.metric("Unique Genders", unique_values)
                    elif title == 'Top 10 Countries' and country_col:
                        unique_countries = df[country_col].nunique()
                        st.metric("Countries Represented", unique_countries)
                    elif title == 'Top 10 Organizations' and org_col:
                        unique_orgs = df[org_col].nunique()
                        st.metric("Organizations", unique_orgs)
        
        # Download demographic data
        demo_data = {}
        if 'gender' in df.columns:
            demo_data['Gender'] = df['gender'].value_counts().to_dict()
        if country_col:
            demo_data['Country'] = df[country_col].value_counts().to_dict()
        if org_col:
            demo_data['Organization'] = df[org_col].value_counts().to_dict()
        
        download_text_button(str(demo_data), "ersilia_demographic_data.txt", "📥 Download Demographic Data")
    else:
        st.info("No demographic data available for analysis")
        
        fig_demo = go.Figure()
        fig_demo.update_layout(
            title='No Demographic Data Available',
            annotations=[dict(text="Demographic data not available", x=0.5, y=0.5, showarrow=False)],
            height=300
        )
        st.plotly_chart(fig_demo, use_container_width=True)


def _show_complete_dashboard(df, df_ended, starts_by_quarter, ends_by_quarter, role_counts):
    """Tab 6: Complete Dashboard"""
    st.markdown("#### 📊 Complete Community Dashboard")
    
    # Calcular dades de flux
    all_quarters = sorted(set(list(starts_by_quarter.index) + list(ends_by_quarter.index)))
    starts_data = [starts_by_quarter.get(q, 0) for q in all_quarters]
    ends_data = [ends_by_quarter.get(q, 0) for q in all_quarters]
    net_data = [s - e for s, e in zip(starts_data, ends_data)]
    quarters_str = [str(q) for q in all_quarters]
    
    # Calcular mètriques per la taula
    total_incorporations = sum(starts_data)
    total_ends = sum(ends_data)
    current_active = total_incorporations - total_ends
    retention_rate = (1 - total_ends/total_incorporations)*100 if total_incorporations > 0 else 0
    
    # Crear el dashboard
    dashboard = make_subplots(
        rows=3, cols=2,
        subplot_titles=(
            'Quarterly Incorporations',
            'Collaboration Duration',
            'Role Distribution',
            'Community Flow',
            'Key Statistics',
            'Demographic Analysis'
        ),
        specs=[
            [{"type": "bar"}, {"type": "histogram"}],
            [{"type": "domain"}, {"type": "xy"}],
            [{"type": "table"}, {"type": "bar"}]
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.15
    )
    
    # 1. Quarterly Incorporations
    dashboard.add_trace(
        go.Bar(
            x=starts_by_quarter.index.astype(str), 
            y=starts_by_quarter.values, 
            name='Incorporations',
            marker_color='green',
            showlegend=False
        ),
        row=1, col=1
    )
    
    # 2. Duration Histogram
    if not df_ended.empty and 'duration_months' in df_ended.columns:
        dashboard.add_trace(
            go.Histogram(
                x=df_ended['duration_months'], 
                nbinsx=15, 
                name='Duration',
                marker_color='purple',
                showlegend=False
            ),
            row=1, col=2
        )
    
    # 3. Role Distribution
    top_roles_count = min(10, len(role_counts))
    dashboard.add_trace(
        go.Pie(
            labels=role_counts.index[:top_roles_count],
            values=role_counts.values[:top_roles_count],
            name='Roles',
            hole=0.3,
            showlegend=False
        ),
        row=2, col=1
    )
    
    # 4. Community Flow
    dashboard.add_trace(
        go.Scatter(
            x=quarters_str,
            y=net_data,
            mode='lines+markers',
            name='Net Flow',
            line=dict(color='blue', width=2),
            marker=dict(size=6),
            showlegend=False
        ),
        row=2, col=2
    )
    
    dashboard.add_trace(
        go.Bar(
            x=quarters_str,
            y=starts_data,
            name='Starts',
            marker_color='green',
            opacity=0.5,
            showlegend=True
        ),
        row=2, col=2
    )
    
    if not df_ended.empty:
        dashboard.add_trace(
            go.Bar(
                x=quarters_str,
                y=ends_data,
                name='Ends',
                marker_color='red',
                opacity=0.5,
                showlegend=True
            ),
            row=2, col=2
        )
    
    # 5. Statistics Table
    stats_table_data = [
        ['Metric', 'Value'],
        ['Total Members', len(df)],
        ['Active Members', df['end_date'].isna().sum()],
        ['Historical Members', df['end_date'].notna().sum()],
        ['Unique Roles', len(role_counts)],
        ['Total Starts', total_incorporations],
        ['Total Ends', total_ends],
        ['Net Flow', current_active],
        ['Retention Rate', f"{retention_rate:.1f}%"],
        ['First Incorporation', df['start_date'].min().strftime('%Y-%m') if not df['start_date'].isna().all() else 'N/A'],
        ['Last Incorporation', df['start_date'].max().strftime('%Y-%m') if not df['start_date'].isna().all() else 'N/A']
    ]
    
    dashboard.add_trace(
        go.Table(
            header=dict(
                values=[row[0] for row in stats_table_data], 
                fill_color='lightgrey', 
                align='left', 
                font=dict(size=11, color='black')
            ),
            cells=dict(
                values=[[row[1] for row in stats_table_data[1:]]],
                align='left',
                font=dict(size=11)
            )
        ),
        row=3, col=1
    )
    
    # 6. Demographic Analysis
    demographic_available = False
    demographic_trace = None
    
    if 'gender' in df.columns and not df['gender'].isna().all():
        gender_counts = df['gender'].value_counts().head(5)
        demographic_trace = go.Bar(
            x=gender_counts.index, 
            y=gender_counts.values, 
            name='Gender',
            marker_color='lightcoral'
        )
        demographic_available = True
    elif 'country' in df.columns and not df['country'].isna().all():
        country_counts = df['country'].value_counts().head(5)
        demographic_trace = go.Bar(
            x=country_counts.index, 
            y=country_counts.values, 
            name='Country',
            marker_color='lightblue'
        )
        demographic_available = True
    elif 'organisation' in df.columns and not df['organisation'].isna().all():
        org_counts = df['organisation'].value_counts().head(5)
        demographic_trace = go.Bar(
            x=org_counts.index, 
            y=org_counts.values, 
            name='Organization',
            marker_color='lightgreen'
        )
        demographic_available = True
    
    if demographic_available and demographic_trace:
        dashboard.add_trace(demographic_trace, row=3, col=2)
    else:
        dashboard.add_trace(
            go.Bar(
                x=['No data'],
                y=[0],
                name='No Demographic Data',
                marker_color='gray'
            ),
            row=3, col=2
        )
    
    dashboard.update_layout(
        height=1000,
        title_text=f"📊 Complete Community Dashboard - {len(df)} Members",
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    dashboard.update_xaxes(tickangle=45, row=1, col=1)
    dashboard.update_xaxes(tickangle=45, row=3, col=2)
    
    st.plotly_chart(dashboard, use_container_width=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        download_html_button(dashboard, "ersilia_community_complete_dashboard.html", "📥 Download Complete Dashboard (HTML)")

def _show_summary_statistics(df, df_ended, starts_by_quarter, role_counts):
    """Show summary statistics at the bottom"""
    st.markdown("---")
    st.markdown("### 📋 Community Analysis Summary")
    
    all_quarters = list(starts_by_quarter.index)
    starts_data = [starts_by_quarter.get(q, 0) for q in all_quarters]
    total_incorporations = sum(starts_data)
    total_ends = len(df_ended)
    current_active = total_incorporations - total_ends
    retention_rate = (1 - total_ends/total_incorporations)*100 if total_incorporations > 0 else 0
    
    summary_col1, summary_col2, summary_col3 = st.columns(3)
    
    with summary_col1:
        st.markdown("**📊 Basic Metrics**")
        st.write(f"Total Members: {len(df)}")
        st.write(f"Active Members: {df['end_date'].isna().sum()}")
        st.write(f"Unique Roles: {len(role_counts)}")
    
    with summary_col2:
        st.markdown("**📅 Timeline**")
        if not df['start_date'].isna().all():
            st.write(f"First: {df['start_date'].min().strftime('%Y-%m-%d')}")
            st.write(f"Last: {df['start_date'].max().strftime('%Y-%m-%d')}")
        st.write(f"Quarterly Peak: {starts_by_quarter.idxmax() if not starts_by_quarter.empty else 'N/A'}")
    
    with summary_col3:
        st.markdown("**📈 Performance**")
        if not df_ended.empty:
            st.write(f"Avg Duration: {df_ended['duration_months'].mean():.1f} months")
        st.write(f"Retention Rate: {retention_rate:.1f}%")
        st.write(f"Net Growth: {current_active}")
    
    # Download all community data
    st.markdown("---")
    with st.expander("📥 Download All Community Data"):
        col1, col2 = st.columns(2)
        with col1:
            download_csv_button(df, "ersilia_community_complete.csv", "📥 Download Complete Community Data (CSV)")
        with col2:
            summary_text = f"""
            ERSILIA COMMUNITY SUMMARY
            ========================
            Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
            
            BASIC METRICS
            -------------
            Total Members: {len(df)}
            Active Members: {df['end_date'].isna().sum()}
            Ended Collaborations: {df['end_date'].notna().sum()}
            Unique Roles: {len(role_counts)}
            
            TIMELINE
            --------
            First Incorporation: {df['start_date'].min().strftime('%Y-%m-%d') if not df['start_date'].isna().all() else 'N/A'}
            Last Incorporation: {df['start_date'].max().strftime('%Y-%m-%d') if not df['start_date'].isna().all() else 'N/A'}
            Quarterly Peak: {starts_by_quarter.idxmax() if not starts_by_quarter.empty else 'N/A'}
            
            PERFORMANCE
            -----------
            Retention Rate: {retention_rate:.1f}%
            Net Growth: {current_active}
            """
            download_text_button(summary_text, "ersilia_community_summary.txt", "📥 Download Summary (TXT)")