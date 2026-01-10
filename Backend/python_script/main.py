import os
import pandas as pd
import numpy as np

# Get the directory of the current script
script_dir = os.path.dirname(__file__)

# Construct path for the anime.csv file
anime_path = os.path.join(script_dir, '..', '..', 'data', 'anime.csv')

# --- 1. Load the dataset ---
try:
    anime_df = pd.read_csv(anime_path)
    print("Anime data loaded successfully.")
    print("Original Anime Columns:", anime_df.columns.tolist())
    print("Dataset shape:", anime_df.shape)
    print(anime_df.head())
except FileNotFoundError:
    print(f"Error: {anime_path} not found. Please make sure the file is in the correct directory.")
    exit()

# --- 2. Data Cleaning and Preparation ---

# Remove duplicates (using inplace=True or reassigning)
anime_df.drop_duplicates(inplace=True)
# Or: anime_df = anime_df.drop_duplicates()
print(f"\nDataset shape after dropping duplicates: {anime_df.shape}")

# Select the relevant columns for popularity-based recommendations
# Include columns for identification, display, and popularity metrics
required_cols = ['MAL_ID', 'Name', 'Genres', 'Episodes', 'Score', 'Popularity', 'Type', 'Ranked', 'Members', 'Favorites']

# Check if all required columns exist before selecting
available_cols = [col for col in required_cols if col in anime_df.columns]
anime_popular = anime_df[available_cols].copy() # Select available cols and create a copy

# Ensure 'Score', 'Popularity', 'Ranked', 'Members', 'Favorites' are numeric
# Coerce errors will turn non-numeric entries into NaN
numeric_cols = ['Score', 'Popularity', 'Ranked', 'Members', 'Favorites']
for col in numeric_cols:
    if col in anime_popular.columns:
        anime_popular[col] = pd.to_numeric(anime_popular[col], errors='coerce')

# Drop rows where essential columns for popularity calculation might be missing
# Decide which columns are essential for your chosen metric
# For example, if using Members or Popularity, drop NaNs in those
essential_for_ranking = ['Name'] # Name is essential for display
if 'Members' in anime_popular.columns:
    essential_for_ranking.append('Members')
if 'Popularity' in anime_popular.columns:
     essential_for_ranking.append('Popularity')
if 'Score' in anime_popular.columns:
    essential_for_ranking.append('Score')


anime_popular.dropna(subset=essential_for_ranking, inplace=True)

print("\nData columns after selecting and cleaning:", anime_popular.columns.tolist())
print("Dataset shape after cleaning:", anime_popular.shape)
print(anime_popular.head())

# --- 3. Rank Anime based on Popularity Metric ---

# Choose your preferred popularity metric to sort by:
# Option A: Sort by 'Popularity' rank (lower number is more popular)
# anime_ranked = anime_popular.sort_values(by='Popularity', ascending=True)
# print("\nRanking anime by: Popularity (Rank)")

# Option B: Sort by 'Members' count (higher number is more popular)
anime_ranked = anime_popular.sort_values(by='Members', ascending=False)
print("\nRanking anime by: Members Count")

# Option C: Sort by 'Score' (Higher is better - use with caution for pure popularity)
# anime_ranked = anime_popular.sort_values(by='Score', ascending=False)
# print("\nRanking anime by: Score")

# Option D: Weighted Score (More robust - combine Score and Members)
# Requires defining m and C, similar to the previous detailed example
# (Code for weighted score calculation from previous response can be inserted here if desired)
# If using weighted score, remember to drop NaNs created by the weighted score calculation.


# --- 4. Generate Recommendations ---

def get_popular_recommendations(n=4000):
    """
    Returns the top N most popular anime based on the chosen ranking.
    """
    # Select the top N from the ranked list
    # Include the ranking column in the output for verification
    if 'Popularity' in anime_ranked.columns:
         ranking_col_display = 'Popularity' # Show rank if available
    elif 'Members' in anime_ranked.columns:
         ranking_col_display = 'Members' # Show members if ranking by members
    elif 'Score' in anime_ranked.columns:
         ranking_col_display = 'Score' # Show score if ranking by score
    else:
         ranking_col_display = None

    if ranking_col_display:
        top_n_recommendations = anime_ranked.head(n)[['MAL_ID', 'Name', ranking_col_display]]
    else:
         top_n_recommendations = anime_ranked.head(n)[['MAL_ID', 'Name']]


    return top_n_recommendations

# Get the top N recommendations (default is 10)
top_recommendations = get_popular_recommendations()

print(f"\nTop {4000} Popular Anime Recommendations:")
print(top_recommendations)

# --- Example: Get top 5 recommendations ---
# top_5 = get_popular_recommendations(n=5)
# print("\nTop 5 Popular Anime Recommendations:")
# print(top_5)