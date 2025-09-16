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
data_dir = os.path.join(script_dir, 'data') # This correctly points to backend/python_script/data
anime_new_df_path = os.path.join(data_dir, 'anime_new_df.csv')
anime_similarity_path = os.path.join(data_dir, 'anime_similarity.pkl')

# --- Load Data ---
try:
    sys.stderr.write("Attempting to load anime data...\n")
    sys.stderr.write(f"Looking for anime_new_df.csv at: {anime_new_df_path}\n")
    sys.stderr.write(f"Looking for anime_similarity.pkl at: {anime_similarity_path}\n")

    # Check if files exist before attempting to load (redundant with Node.js check, but good for standalone testing)
    if not os.path.exists(anime_new_df_path):
         sys.stderr.write(f"Error: anime_new_df.csv not found at {anime_new_df_path}\n")
         raise FileNotFoundError(anime_new_df_path)
    if not os.path.exists(anime_similarity_path):
         sys.stderr.write(f"Error: anime_similarity.pkl not found at {anime_similarity_path}\n")
         raise FileNotFoundError(anime_similarity_path)


    anime_new_df = pd.read_csv(anime_new_df_path)
    with open(anime_similarity_path, 'rb') as f:
        anime_similarity = pickle.load(f) # Renamed variable to avoid confusion
    sys.stderr.write("Anime data and similarity matrix loaded successfully.\n")
    # Ensure the index of the dataframe is reset or aligned if necessary
    # For simple cases like this, reading from CSV usually maintains order
    # but double-checking the logic if issues arise is good practice.
    # anime_new_df.reset_index(drop=True, inplace=True) # Add this if indices got messed up

except FileNotFoundError:
    # This error is caught if the specific data files are not found
    sys.stderr.write(f"Error: Required anime data files not found. Looked for: {anime_new_df_path}, {anime_similarity_path}\n")
    # Print JSON error message to stdout as expected by Node.js
    print(json.dumps({"error": "Required anime data files (anime_new_df.csv or anime_similarity.pkl) not found. Please run anime_initial_processing.py first.", "message": "Anime data files missing."}))
    sys.exit(1) # Exit with an error code
except Exception as e:
    # Catch any other exceptions during loading
    sys.stderr.write(f"An error occurred loading anime data: {e}\n")
    # Print JSON error message to stdout
    print(json.dumps({"error": f"An error occurred loading anime data: {e}", "message": "Anime data loading failed."}))
    sys.exit(1) # Exit with an error code


# --- Recommendation Function ---
def recommend_anime(title):
    sys.stderr.write(f"Attempting to recommend anime for title: '{title}'\n")

    # Find the index of the anime title
    # Use case-insensitive matching and strip whitespace for better robustness
    title_list = anime_new_df['title'].str.lower().str.strip()
    title_cleaned = title.lower().strip()

    sys.stderr.write(f"Searching for cleaned anime title: '{title_cleaned}'\n")

    # Check if the title exists
    if title_cleaned not in title_list.values:
        sys.stderr.write(f"Anime title '{title}' not found in the database.\n")
        # Return an empty list and an error message in the expected JSON format
        return {"recommendations": [], "error": f"Anime title '{title}' not found in the database.", "message": "Title not found."}

    sys.stderr.write("Anime title found. Getting index...\n")
    # Get the index of the title
    try:
        # Use .index[0] to get the first match if there are duplicates (though title should be unique)
        title_index = title_list[title_list == title_cleaned].index[0]
        sys.stderr.write(f"Anime title index found: {title_index}\n")
    except IndexError:
         # This case should ideally be caught by the check above, but as a fallback
        sys.stderr.write(f"Error finding index for anime title '{title}'. This is unexpected after finding the title.\n")
        return {"recommendations": [], "error": f"Error finding index for anime title '{title}'.", "message": "Index lookup failed."}
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred during anime index lookup: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred during anime index lookup: {e}", "message": "Index lookup failed."}


    sys.stderr.write("Getting anime similarity scores...\n")
    # Get the similarity scores for this title
    try:
        distances = anime_similarity[title_index] # Use anime_similarity matrix
        sys.stderr.write("Anime similarity scores retrieved.\n")
    except IndexError:
        sys.stderr.write(f"IndexError: title_index ({title_index}) is out of bounds for anime similarity matrix (shape {anime_similarity.shape}). This indicates a data mismatch.\n")
        return {"recommendations": [], "error": f"Anime data mismatch error: Index {title_index} out of bounds for similarity matrix.", "message": "Data mismatch error."}
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred accessing anime similarity matrix: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred accessing anime similarity matrix: {e}", "message": "Similarity access failed."}


    sys.stderr.write("Sorting anime recommendations...\n")
    # Get the indices of the top 10 most similar titles (excluding itself)
    # enumerate creates (index, distance) pairs
    # sort by distance in descending order
    # [1:11] slices to get the top 10, skipping the first element (the title itself)
    try:
        recommended_indices = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:11] # Get top 10
        sys.stderr.write(f"Top 10 anime indices found: {recommended_indices}\n")
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred during sorting anime recommendations: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred during sorting anime recommendations: {e}", "message": "Sorting failed."}


    sys.stderr.write("Fetching recommended anime titles...\n")
    recommended_titles = []
    try:
        for i in recommended_indices:
            # i is a tuple: (index, distance)
            # Get the title from anime_new_df using the index
            recommended_titles.append(anime_new_df.iloc[i[0]].title)
        sys.stderr.write("Recommended anime titles fetched.\n")
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred fetching recommended anime titles: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred fetching recommended anime titles: {e}", "message": "Fetching titles failed."}


    sys.stderr.write("Anime recommendation process completed successfully.\n")
    return {"recommendations": recommended_titles, "message": "Recommendations found."}

# --- Main Execution (when script is called) ---
if __name__ == "__main__":
    sys.stderr.write("anime_recommender.py script started.\n")
    # Check if a title was provided as a command-line argument
    if len(sys.argv) > 1:
        input_title = sys.argv[1]
        sys.stderr.write(f"Received command line argument: '{input_title}'\n")
        # Call the recommend function
        result = recommend_anime(input_title) # Call the anime specific function
        # Print the result as a JSON string to standard output
        print(json.dumps(result))
        sys.stderr.write("Result printed to stdout.\n")
    else:
        # If no argument is provided, print an error message
        sys.stderr.write("Error: No anime title provided as a command-line argument.\n")
        # Print JSON error message to stdout
        print(json.dumps({"error": "No anime title provided. Usage: python anime_recommender.py \"Title\"", "message": "No argument provided."}))
        sys.exit(1) # Exit with an error code

sys.stderr.write("anime_recommender.py script finished.\n")
