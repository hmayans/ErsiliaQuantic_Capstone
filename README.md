# Ersilia Stats App

## Overview
This Streamlit app provides interactive analytics and visualizations for the Ersilia Open Source Initiative. It integrates data from Airtable, GitHub, and other sources to present:
- **Project and Repository Analytics:** Overview of all Ersilia projects and their lifecycles, with sorting by most recent activity.
- **Community Insights:** Visualizations of community growth, member roles, and engagement over time.
- **Publications:** Impact analysis, relevance scoring, and filtering (e.g., by senior authors) for all Ersilia-related publications.
- **Data Summaries:** Quick summaries and quality reports for all imported datasets.
- **Funding and Events:** Overview of grants, donations, conferences, and events.

## Setup
1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd <repo-folder>
   ```
2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv ersilia-stats
   source ersilia-stats/bin/activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the App
To launch locally:
```bash
streamlit run app/streamlit_app.py
```

## Airtable Data Fetching
Airtable data is fetched **directly via the API** when the app loads and kept in Streamlit's in-memory cache (no CSV files written to disk). Provide your Airtable personal access token either:
- as the `AIRTABLE_API_KEY` environment variable (pre-fills the sidebar field), or
- by entering it manually in the app sidebar.

The table/base identifiers are read from `data/airtable_api_identifiers.csv`.

If you need to export the data to CSV files manually (e.g. for offline use), run:
```bash
python3 scripts/fetch_airtable.py -t data/airtable_api_identifiers.csv -o data/air_tables/
```

## Deployment
### Public (Streamlit Cloud)
- Ensure the main app is at `app/streamlit_app.py`.
- Add a `.streamlit/config.toml` if needed.
- Push to GitHub and connect the repo to Streamlit Cloud.

### Private (Ersilia)
- Set up the environment as above.
- Configure secrets and environment variables as needed.
- Run the app on your internal server.

## Notes
- To show only senior authors, uncomment the relevant lines in `app/sections/publications.py`.
- To filter by year, add a Streamlit selectbox and filter the DataFrame accordingly.

