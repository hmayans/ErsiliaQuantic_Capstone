"""
Sections package for Streamlit app.
Each section corresponds to a tab in the main navigation.
"""

from .overview import show as show_overview
from .project_lifecycle import show as show_project_lifecycle
from .publications import show as show_publications
from .repositories import show as show_repositories
from .community import show as show_community
from .data_summary import show as show_data_summary

__all__ = [
    'show_overview',
    'show_project_lifecycle',
    'show_publications',
    'show_repositories',
    'show_community',
    'show_data_summary'
]