import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from dotenv import load_dotenv
import numpy as np
import networkx as nx
from currency_converter import CurrencyConverter
from datetime import datetime
import ast
from tqdm import tqdm
import time
import requests
from collections import Counter


load_dotenv()
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')


"""
Data loading module for Ersilia analytics.
Handles loading and initial processing of Airtable data.
"""


def generate_df_from_airtable(airtable_path):
    """"
    This function accepts an airtable path and returns a dictionary of dataframes
    with renamed columns to avoid duplicates across tables.
    
    It allows to get each table as dataframe"""
    airtable_data = {}
    for file in os.listdir(airtable_path):
        if file.endswith('.csv'):
            table_name = file.split('_')[0].replace(' ', '_')
        df = pd.read_csv(os.path.join(airtable_path, file))
        df.columns = [col.strip().lower().replace(' ', '_') for col in df.columns]
        airtable_data[table_name] = df

    # rename_dict = {}
    # for table_name, df in airtable_data.items():
        
    #     for col in df.columns:
    #         # if col in duplicates and col != "airtable_id":
    #         rename_dict[col] = f"{col}_{table_name}"
        
    #     if rename_dict:
    #         airtable_data[table_name] = df.rename(columns=rename_dict)


    return airtable_data

def load_all_data(airtable_path, github_token=GITHUB_TOKEN, repos_csv_path=None):
    """
    Load and process all data tables with optional GitHub enrichment.
    
    Args:
        airtable_path (str): Path to Airtable data
        github_token (str, optional): GitHub token for repository data
        repos_csv_path (str, optional): Path to cached repositories CSV
        
    Returns:
        dict: Dictionary with all processed DataFrames
    """
   
    airtable_data = generate_df_from_airtable(airtable_path)
    
    # Process lists to strings for all tables
    for table_name, df in airtable_data.items():
        processed_df, list_cols = lists_to_strings(df, cols=None, separator=" | ")
        airtable_data[table_name] = processed_df
    
    # Extract individual tables
    data = {
        'organisations': airtable_data.get('organisations', pd.DataFrame()),
        'donations': airtable_data.get('donations', pd.DataFrame()),
        'conferences': airtable_data.get('conferences', pd.DataFrame()),
        'events': airtable_data.get('events', pd.DataFrame()),
        'projects': date_columns(airtable_data.get('projects', pd.DataFrame())),
        'publications': airtable_data.get('publications', pd.DataFrame()),
        'grants': airtable_data.get('grants', pd.DataFrame()),
        'community': date_columns(airtable_data.get('community', pd.DataFrame())),
        'blogposts': airtable_data.get('blogposts', pd.DataFrame()),
        'contacts': airtable_data.get('contacts', pd.DataFrame()),
        'countries': airtable_data.get('countries', pd.DataFrame())
    }
    
    # Handle repositories (with GitHub enrichment)
    if repos_csv_path and os.path.exists(repos_csv_path):
        data['repositories'] = pd.read_csv(repos_csv_path)
        if 'start_date' in data['repositories'].columns:
            data['repositories']['start_date'] = pd.to_datetime(data['repositories']['start_date'], errors='coerce')
    else:
        data['repositories'] = airtable_data.get('repositories', pd.DataFrame())
        if github_token and not data['repositories'].empty:
            data['repositories'] = fetch_repo_creation_dates(
                data['repositories'], 
                github_token=github_token
            )
            if repos_csv_path:
                data['repositories'].to_csv(repos_csv_path, index=False)
    
    # Add period columns for repositories
    if 'start_date' in data['repositories'].columns:
        data['repositories']['start_year'] = data['repositories']['start_date'].dt.year
        data['repositories']['start_quarter'] = 'Q' + data['repositories']['start_date'].dt.quarter.astype(str)
        data['repositories']['start_period'] = data['repositories']['start_date'].dt.to_period('Q')
    
    return data

def date_columns(df):
    """
    Process date-related columns in a DataFrame.
    
    Args:
        df (pd.DataFrame): DataFrame with start_date and/or end_date columns
        
    Returns:
        pd.DataFrame: DataFrame with processed dates and duration
    """
    df = df.copy()
    
    date_cols = [col for col in ['start_date', 'end_date'] if col in df.columns]
    
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors='coerce')
    
    if 'start_date' in df.columns and 'end_date' in df.columns:
        df['duration_days'] = (df['end_date'] - df['start_date']).dt.days
    
    if 'start_date' in df.columns:
        df['start_year'] = df['start_date'].dt.year
        df['start_quarter'] = 'Q' + df['start_date'].dt.quarter.astype(str)
        df['start_q_y'] = df['start_date'].dt.to_period('Q')
    
    if 'end_date' in df.columns:
        df['end_q_y'] = df['end_date'].dt.to_period('Q')
    
    return df

# def date_columns(df):
#     """
#     Process date-related columns in a DataFrame
#     """

#     # Check if essential columns exist
#     if 'start_date' not in df.columns or 'end_date' not in df.columns:
#         print(f"DataFrame missing start_date or end_date columns")
#         return df
    
#     # Create a copy to avoid warnings
#     df = df.copy()
    
#     # Convert dates
#     df['start_date'] = pd.to_datetime(df['start_date'], errors='coerce')
#     df['end_date'] = pd.to_datetime(df['end_date'], errors='coerce')
    
#     # Calculate duration
#     df['duration_days'] = (df['end_date'] - df['start_date']).dt.days

#     # Process year columns if they exist
#     for col in ['start_year', 'end_year']:
#         if col in df.columns and not df[col].isnull().all():
#             df[col] = df[col].astype('Int64')

#     # Create quarter-year strings if columns exist
#     df['start_q_y'] = df['start_date'].dt.to_period('Q')
#     df['end_q_y'] = df['end_date'].dt.to_period('Q')
#     # if all(col in df.columns for col in ['start_quarter', 'start_year']):
#     #     df['start_q_y'] = df['start_quarter'] + '_' + df['start_year'].astype(str)
    
#     # if all(col in df.columns for col in ['end_quarter', 'end_year']):
#     #     df['end_q_y'] = df['end_quarter'] + '_' + df['end_year'].astype(str)

#     # Calculate and print average duration
#     # if 'duration_days' in df.columns and not df['duration_days'].isnull().all():
#     #     avg_duration = df['duration_days'].mean()
#     #     print(f"Average Project Duration: {avg_duration:.2f} days")
#     # else:
#     #     print(f"Could not calculate average duration")

#     return df


def fetch_repo_creation_dates(df_repos, org_name="ersilia-os", github_token=None, delay=0.1):
    """
    Fetch creation dates for all repositories in the DataFrame from GitHub API.
    
    Args:
        df_repos (pd.DataFrame): DataFrame with repository data (must have 'name' column)
        org_name (str): GitHub organization name
        github_token (str, optional): GitHub personal access token (optional)
        delay (float): Seconds between API calls to avoid rate limiting
    
    Returns:
        pd.DataFrame: Original DataFrame with added 'repo_created_at' column
    """

    df = df_repos.copy()
    
    headers = {'Authorization': f'token {github_token}'} if github_token else {}
    
    creation_dates = []
    success_count = 0
    total = len(df)
    
    df['title'] = df['title'].fillna(df['url'].str.extract(r'github\.com/ersilia-os/([^/]+)', expand=False))

    print(f"Fetching creation dates for {total} repositories from GitHub...")
    
    for idx, row in tqdm(df.iterrows(), total=total, desc="Processing"):
        repo_name = row['name']
        url = f"https://api.github.com/repos/{org_name}/{repo_name}"
        
        try:
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                creation_dates.append(data.get('created_at'))
                success_count += 1
            elif response.status_code == 404:
                creation_dates.append(None)  # Repository doesn't exist
            elif response.status_code == 403 and 'rate limit' in response.text.lower():
                print(f"\nRate limit hit. Waiting 60 seconds...")
                time.sleep(60)
                # Retry
                response = requests.get(url, headers=headers)
                if response.status_code == 200:
                    data = response.json()
                    creation_dates.append(data.get('created_at'))
                    success_count += 1
                else:
                    creation_dates.append(None)
            else:
                creation_dates.append(None)
                
        except Exception as e:
            print(f"\nError fetching {row['title']}: {e}")
            creation_dates.append(None)
        
        time.sleep(delay)
    
    df['start_date'] = pd.to_datetime(creation_dates)
    
    print(f"\nSuccessfully fetched {success_count} out of {total} repositories")
    print(f"Failed to fetch: {total - success_count}")

    # if 'start_date' in df.columns:
    #     # Extract components while still as datetime64
    #     df['start_year'] = df['start_date'].dt.year
    #     df['start_quarter'] = 'Q' + df['start_date'].dt.quarter.astype(str)
    #     #df['start_q_y'] = df['start_quarter'] + '_' + df['start_year'].astype(str)
    #     df['start_period'] = df['start_date'].dt.to_period('Q')
    
    return df

def generate_data_quality_report(data_dict):
    """Generates a report on the completeness of the data."""
    print("--- DATA QUALITY REPORT ---")
    report_list = []
    for table_name, df in data_dict.items():
        for col in df.columns:
            total_rows = len(df)
            non_null_rows = df[col].notna().sum()
            completeness = ((non_null_rows / total_rows) * 100)
            report_list.append([table_name, col, total_rows, non_null_rows, round(completeness,2)])
    
    report_df = pd.DataFrame(report_list, columns=['table', 'column', 'total_rows', 'non_null_rows', 'completeness'])
    completeness_df = (
        report_df
        .groupby('table', as_index=False)['completeness']
        .mean()
        .round(2)
        .rename(columns={'completeness': 'average_completeness'})
    )
    print("\nAverage completeness per table:")
    print(completeness_df)
    
    incomplete_cols = report_df[report_df['completeness'] != '100.00%'].sort_values(by='completeness', ascending=True)
    if incomplete_cols.empty:
        print("All columns are 100% complete!")
    else:
        print(incomplete_cols)
    print("\n" + "="*50 + "\n")
    return report_df

def parse_string_list(df):
    """Cleans and converts list-type columns in a DataFrame to pipe-separated strings."""
    df = df.copy()
    for col in df.columns:
        if df[col].astype(str).str.contains(r'\[.*\]').any():
            try:
                df[col] = df[col].apply(
                    lambda x: eval(x) if isinstance(x, str) and x.startswith('[') else x
                )
            except:
                continue
    return df

def lists_to_strings(df,  cols=None, separator=" | "):
    """
    Converteix columnes amb llistes a strings separades per un caràcter.
    
    Args:
        df: DataFrame d'entrada
        cols: Columnes específiques a processar (None per a totes)
        separator: Separador a utilitzar (per defecte " | ")
    
    Returns:
        DataFrame amb les llistes convertides a strings
    """
    list_cols = []
    df_cleaned = parse_string_list(df)
    
    # Identificar columnes amb llistes
    if cols is None:
        for col in df.columns:
            if df_cleaned[col].apply(lambda x: isinstance(x, list)).any():
                list_cols.append(col)
    else:
        for col in (cols if isinstance(cols, list) else [cols]):
            if col in df_cleaned.columns and df_cleaned[col].apply(lambda x: isinstance(x, list)).any():
                list_cols.append(col)
    
    
    # Convertir llistes a strings
    if list_cols:
        df_converted = df_cleaned.copy()
        for col in list_cols:
            df_converted[col] = df_converted[col].apply(
                lambda x: separator.join(map(str, x)) if isinstance(x, list) and x else x
            )
        return df_converted, list_cols

    return df_cleaned, list_cols

def analyze_multi_value_column(series, separator="|", top_n=10, dropna=False):
    """
    Analitza una columna que conté múltiples valors separats per un separador.
    
    Args:
        series: pd.Series amb els valors
        separator: Separador que divideix els valors (per defecte "|")
        top_n: Nombre de resultats principals a mostrar
        dropna: Si True, ignora valors NaN
    
    Returns:
        dict amb estadístiques i DataFrame amb resultats
    """
    if dropna:
        series = series.dropna()
    
    # Inicialitzar comptador
    counter = Counter()
    total_entries = len(series)
    total_values = 0
    
    # Processar cada entrada
    for entry in series:
        # Separar, netejar espais i eliminar valors buits
        values = [v.strip() for v in str(entry).split(separator) if v.strip()]
        if values:
            counter.update(values)
            total_values += len(values)
    
    # Estadístiques bàsiques
    stats = {
        'total_entries': total_entries,
        'total_unique_values': len(counter),
        'total_values': total_values,
        'avg_values_per_entry': total_values / total_entries if total_entries > 0 else 0
    }
    
    # Crear DataFrame amb els resultats
    df_results = pd.DataFrame({
        'value': list(counter.keys()),
        'count': list(counter.values()),
        'percentage': [count / total_entries * 100 for count in counter.values()]
    })
    
    # Ordenar per count
    df_results = df_results.sort_values('count', ascending=False).reset_index(drop=True)
    
    # Mostrar estadístiques
    print(f"Col {series} stats:")
    print(f"  Total analyzed entries: {stats['total_entries']}")
    print(f"  Total unique values: {stats['total_unique_values']}")
    print(f"  Total values: {stats['total_values']}")
    print(f"  Avg values per entry: {stats['avg_values_per_entry']:.2f}")
    print(f"\nTop {top_n} more freq values:")
    print(df_results.head(top_n).to_string(index=False))
    
    return stats, df_results