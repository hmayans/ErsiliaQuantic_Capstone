

To use `fetch_repo_creation_dates` function with higher rate limits:
1. Create a GitHub personal access token at: https://github.com/settings/tokens
   (No special permissions needed for public repos)
2. Set it as an environment variable:
   - On Mac/Linux: export GITHUB_TOKEN='your_token_here'
   - On Windows (CMD): set GITHUB_TOKEN=your_token_here
   - On Windows (PowerShell): $env:GITHUB_TOKEN='your_token_here'
3. Or pass it directly: fetch_repo_creation_dates(df_repos, github_token='your_token')

