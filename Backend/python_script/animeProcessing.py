import numpy as np
import pandas as pd
import ast
import pickle
import os
import sys
import re
from nltk.stem.porter import PorterStemmer
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Get the directory of the current script
script_dir = os.path.dirname(__file__)

# Define paths
anime_csv_path = os.path.join(script_dir, '..', '..', 'data', 'anime23.csv')
output_data_dir = os.path.join(script_dir, 'data')
anime_new_df_path = os.path.join(output_data_dir, 'anime_new_df.csv')
anime_similarity_path = os.path.join(output_data_dir, 'anime_similarity.pkl')

# Ensure output directory exists
if not os.path.exists(output_data_dir):
    os.makedirs(output_data_dir)
    sys.stderr.write(f"Created directory: {output_data_dir}\n")

# Load anime CSV
try:
    anime = pd.read_csv(anime_csv_path)
    sys.stderr.write("Anime CSV loaded successfully.\n")
except FileNotFoundError as e:
    sys.stderr.write(f"Error: {e}\nEnsure anime.csv is in the specified directory.\n")
    sys.exit(1)
except Exception as e:
    sys.stderr.write(f"Unexpected error: {e}\n")
    sys.exit(1)

# Select and rename relevant columns
anime_relevant = anime[['anime_id', 'Name', 'Genres', 'sypnopsis', 'Producers', 'Studios']].copy()
anime_relevant.rename(columns={'anime_id': 'id', 'Name': 'title'}, inplace=True)

# Handle missing values
for col in ['Genres', 'sypnopsis', 'Producers', 'Studios']:
    if col in anime_relevant.columns:
        anime_relevant[col] = anime_relevant[col].fillna('')

# Helper function to process lists and strings
def split_and_clean(text):
    if isinstance(text, str) and text.strip():
        return [item.strip() for item in text.split(',') if item.strip()]
    return []

def remove_space(L):
    return [i.replace(" ", "") for i in L] if isinstance(L, list) else []

# Process columns
sys.stderr.write("Processing columns...\n")
for col in ['Genres', 'Producers', 'Studios']:
    anime_relevant[col] = anime_relevant[col].apply(split_and_clean)
    anime_relevant[col] = anime_relevant[col].apply(remove_space)
anime_relevant['sypnopsis'] = anime_relevant['sypnopsis'].apply(lambda x: x.split() if isinstance(x, str) else [])
sys.stderr.write("Columns processed.\n")

# Combine into tags
anime_relevant['tags'] = anime_relevant['sypnopsis'] + anime_relevant['Genres'] + anime_relevant['Producers'] + anime_relevant['Studios']

# Create new DataFrame
anime_new_df = anime_relevant[['id', 'title', 'tags']].copy()
anime_new_df['tags'] = anime_new_df['tags'].apply(lambda x: " ".join(x) if isinstance(x, list) else x)

# Stem tags
ps = PorterStemmer()
def stem(text):
    if isinstance(text, str):
        return " ".join([ps.stem(word) for word in re.findall(r'\b\w+\b', text)])
    return ""
anime_new_df['tags'] = anime_new_df['tags'].apply(stem)

# Vectorize tags
cv = CountVectorizer(max_features=5000, stop_words='english')
anime_new_df['tags'] = anime_new_df['tags'].fillna('')
vec = cv.fit_transform(anime_new_df['tags']).toarray()

# Calculate similarity
similarity = cosine_similarity(vec)

# Save data and similarity matrix
anime_new_df.to_csv(anime_new_df_path, index=False)
with open(anime_similarity_path, 'wb') as f:
    pickle.dump(similarity, f)

sys.stderr.write(f"Data saved: {anime_new_df_path}\n")
sys.stderr.write(f"Similarity matrix saved: {anime_similarity_path}\n")
sys.stderr.write("Processing complete.\n")
