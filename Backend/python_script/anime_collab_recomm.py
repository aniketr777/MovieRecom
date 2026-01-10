import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity as cos
import pickle
import sys
import json
import os

# Get the directory of the current script
script_dir = os.path.dirname(__file__)

# Define paths to the saved data relative to the script's directory
data_dir = os.path.join(script_dir, 'data')
rating_df_path = os.path.join(data_dir, 'rating_part1.csv')
anime_collab_path = os.path.join(data_dir, 'anime_collab.pkl')

# --- Load Data ---
try:
    sys.stderr.write("Attempting to load collaborative filtering data...\n")
    sys.stderr.write(f"Looking for rating_part1.csv at: {rating_df_path}\n")
    sys.stderr.write(f"Looking for anime_collab.pkl at: {anime_collab_path}\n")

    # Check if files exist before attempting to load
    if not os.path.exists(rating_df_path):
        sys.stderr.write(f"Error: rating_part1.csv not found at {rating_df_path}\n")
        raise FileNotFoundError(rating_df_path)
    if not os.path.exists(anime_collab_path):
        sys.stderr.write(f"Error: anime_collab.pkl not found at {anime_collab_path}\n")
        raise FileNotFoundError(anime_collab_path)

    rating_df = pd.read_csv(rating_df_path)
    with open(anime_collab_path, 'rb') as f:
        anime_collab_similarity = pickle.load(f)
    sys.stderr.write("Collaborative filtering data and similarity matrix loaded successfully.\n")

except FileNotFoundError:
    sys.stderr.write(f"Error: Required collaborative filtering data files not found. Looked for: {rating_df_path}, {anime_collab_path}\n")
    print(json.dumps({"error": "Required collaborative filtering data files (rating_part1.csv or anime_collab.pkl) not found. Please run preprocessing script first.", "message": "Data files missing."}))
    sys.exit(1)
except Exception as e:
    sys.stderr.write(f"An error occurred loading collaborative filtering data: {e}\n")
    print(json.dumps({"error": f"An error occurred loading collaborative filtering data: {e}", "message": "Data loading failed."}))
    sys.exit(1)

# --- Recommendation Function ---
def recommend_anime_collab(title):
    sys.stderr.write(f"Attempting to recommend anime for title: '{title}'\n")

    # Find the index of the anime title
    title_list = rating_df['title'].str.lower().str.strip()
    title_cleaned = title.lower().strip()

    sys.stderr.write(f"Searching for cleaned anime title: '{title_cleaned}'\n")

    # Check if the title exists
    if title_cleaned not in title_list.values:
        sys.stderr.write(f"Anime title '{title}' not found in the database.\n")
        return {"recommendations": [], "error": f"Anime title '{title}' not found in the database.", "message": "Title not found."}

    sys.stderr.write("Anime title found. Getting index...\n")
    # Get the index of the title
    try:
        title_index = title_list[title_list == title_cleaned].index[0]
        sys.stderr.write(f"Anime title index found: {title_index}\n")
    except IndexError:
        sys.stderr.write(f"Error finding index for anime title '{title}'. This is unexpected after finding the title.\n")
        return {"recommendations": [], "error": f"Error finding index for anime title '{title}'.", "message": "Index lookup failed."}
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred during anime index lookup: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred during anime index lookup: {e}", "message": "Index lookup failed."}

    sys.stderr.write("Getting collaborative similarity scores...\n")
    # Get the similarity scores for this title
    try:
        distances = anime_collab_similarity[title_index]
        sys.stderr.write("Collaborative similarity scores retrieved.\n")
    except IndexError:
        sys.stderr.write(f"IndexError: title_index ({title_index}) is out of bounds for collaborative similarity matrix (shape {anime_collab_similarity.shape}). This indicates a data mismatch.\n")
        return {"recommendations": [], "error": f"Anime data mismatch error: Index {title_index} out of bounds for similarity matrix.", "message": "Data mismatch error."}
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred accessing collaborative similarity matrix: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred accessing collaborative similarity matrix: {e}", "message": "Similarity access failed."}

    sys.stderr.write("Sorting collaborative recommendations...\n")
    # Get the indices of the top 10 most similar titles (excluding itself)
    try:
        recommended_indices = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:11]
        sys.stderr.write(f"Top 10 anime indices found: {recommended_indices}\n")
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred during sorting collaborative recommendations: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred during sorting collaborative recommendations: {e}", "message": "Sorting failed."}

    sys.stderr.write("Fetching recommended anime titles...\n")
    recommended_titles = []
    try:
        for i in recommended_indices:
            recommended_titles.append(rating_df.iloc[i[0]].title)
        sys.stderr.write("Recommended anime titles fetched.\n")
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred fetching recommended anime titles: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred fetching recommended anime titles: {e}", "message": "Fetching titles failed."}

    sys.stderr.write("Collaborative recommendation process completed successfully.\n")
    return {"recommendations": recommended_titles, "message": "Recommendations found."}

# --- Main Execution ---
if __name__ == "__main__":
    sys.stderr.write("anime_collab_recommender.py script started.\n")
    if len(sys.argv) > 1:
        input_title = sys.argv[1]
        sys.stderr.write(f"Received command line argument: '{input_title}'\n")
        result = recommend_anime_collab(input_title)
        print(json.dumps(result))
        sys.stderr.write("Result printed to stdout.\n")
    else:
        sys.stderr.write("Error: No anime title provided as a command-line argument.\n")
        print(json.dumps({"error": "No anime title provided. Usage: python anime_collab_recommender.py \"Title\"", "message": "No argument provided."}))
        sys.exit(1)

sys.stderr.write("anime_collab_recommender.py script finished.\n")