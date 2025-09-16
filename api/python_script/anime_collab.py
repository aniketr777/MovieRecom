import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os

# Get the directory of the current script
script_dir = os.path.dirname(__file__)

# Define paths
anime_df_path = os.path.join(script_dir, '..', '..', 'data', 'rating_complete.csv')
output_data_dir = os.path.join(script_dir, 'data')
animeData = os.path.join(output_data_dir, 'anime_collab.pkl')

# Ensure the output directory exists
if not os.path.exists(output_data_dir):
    os.makedirs(output_data_dir)

# Load the dataset
try:
    anime_df = pd.read_csv(anime_df_path)
    print("Anime ratings data loaded successfully.")
except FileNotFoundError as e:
    print(f"Error: {e}")
    sys.exit(1)

# Step 1: Filter users who have rated 100 or more animes
user_rating_counts = anime_df.groupby('user_id')['rating'].count()
users_with_multiple_ratings = user_rating_counts[user_rating_counts >= 150].index
filtered_users_df = anime_df[anime_df['user_id'].isin(users_with_multiple_ratings)]

# Step 2: Filter animes that have received 150 or more ratings
anime_rating_counts = anime_df.groupby('anime_id')['rating'].count()
animes_with_enough_ratings = anime_rating_counts[anime_rating_counts >= 200].index
filtered_anime_df = filtered_users_df[filtered_users_df['anime_id'].isin(animes_with_enough_ratings)]

# Step 3: Create a pivot table
pivot_table = filtered_anime_df.pivot_table(index='user_id', columns='anime_id', values='rating', fill_value=0)

# Step 4: Apply cosine similarity
similarity_matrix = cosine_similarity(pivot_table)

# Step 5: Store the similarity matrix in .pkl format
with open(animeData, 'wb') as f:
    pickle.dump(similarity_matrix, f)

print(f"Similarity matrix saved to {animeData}.")
