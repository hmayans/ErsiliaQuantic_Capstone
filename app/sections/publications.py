"""
Publications section of the Streamlit app.
"""
import streamlit as st
import plotly.express as px
from components.download_buttons import download_csv_button, download_html_button
from cache_utils import calculate_journal_impact_cached, calculate_publication_relevance_cached


def show(df_pubs):
    """Display publications section"""
    st.markdown('<h2 class="sub-header">Publication Impact Analysis</h2>', unsafe_allow_html=True)
    
    # Journal Impact Score
    st.markdown("### 📚 Journal Impact Score")
    
    journal_stats = calculate_journal_impact_cached(df_pubs)
    journal_stats_filtered = journal_stats[journal_stats['article_count'] > 1]
    
    if not journal_stats_filtered.empty:
        fig_journal = px.bar(
            journal_stats_filtered.head(15),
            x='average_citations',
            y=journal_stats_filtered.head(15).index,
            orientation='h',
            title='Journal Impact Score (Avg. Citations per Article)',
            labels={
                'average_citations': 'Average Citations per Article',
                'journal': 'Journal Name'
            },
            hover_data={
                'article_count': True,
                'total_citations': True
            },
            color_discrete_sequence=['#ff4d63']
        )
        fig_journal.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_journal, use_container_width=True)
    
    # Publication Relevance
    st.markdown("### 🎯 Publication Relevance Score")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        w_citations = st.slider("Citations Weight", 0.0, 1.0, 0.25, 0.05)
    with col2:
        w_senior = st.slider("Senior Author Weight", 0.0, 1.0, 0.20, 0.05)
    with col3:
        w_african = st.slider("African Collab Weight", 0.0, 1.0, 0.35, 0.05)
    with col4:
        w_research = st.slider("Research Type Weight", 0.0, 1.0, 0.20, 0.05)
    
    df_pubs_relevance = calculate_publication_relevance_cached(
        df_pubs, w_citations, w_senior, w_african, w_research
    )

    # --- SHOW ONLY SENIOR AUTHORS ---
    # df_pubs_relevance = df_pubs_relevance[df_pubs_relevance['is_senior'] == True]
    # st.info('Showing only publications with senior authors.')
    
    top_n = st.slider("Number of top publications to show", 5, 20, 10)
    top_pubs = df_pubs_relevance.sort_values(by='relevance_score', ascending=False).head(top_n)
    
    fig_relevance = px.bar(
        top_pubs,
        x='relevance_score',
        y='title',
        orientation='h',
        title=f'Top {top_n} Publications by Relevance Score',
        hover_data=['citations', 'is_senior', 'is_african_collaboration'],
        color='relevance_score',
        color_continuous_scale='Viridis'
    )
    fig_relevance.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_relevance, use_container_width=True)
    
    # Download section
    st.markdown("---")
    with st.expander("📥 Download Publication Data"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if 'fig_journal' in locals():
                download_html_button(fig_journal, "ersilia_journal_impact.html", "📥 Download Journal Impact Chart")
        
        with col2:
            if 'fig_relevance' in locals():
                download_html_button(fig_relevance, "ersilia_relevance_scores.html", "📥 Download Relevance Chart")
        
        with col3:
            pub_csv = df_pubs_relevance[['title', 'journal', 'citations', 'is_senior', 
                                        'is_african_collaboration', 'is_research', 'relevance_score']].to_csv(index=False)
            download_csv_button(pub_csv, "ersilia_publications.csv", "📥 Download Publication Data")