import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity as cos
import pickle
import sys
import json
import os

# Get the directory of the current script
# This should be 'movie-Movie_recommender/backend/python_script/' when run by server.js
script_dir = os.path.dirname(__file__)

# Define paths to the saved data relative to the script's directory
# This should correctly point to 'movie-Movie_recommender/backend/python_script/data/'
data_dir = os.path.join(script_dir, 'data')
new_df_path = os.path.join(data_dir, 'new_df.csv')
similarity_path = os.path.join(data_dir, 'similarity.pkl')

# --- Load Data ---
try:
    sys.stderr.write("Attempting to load data...\n")
    sys.stderr.write(f"Looking for new_df.csv at: {new_df_path}\n")
    sys.stderr.write(f"Looking for similarity.pkl at: {similarity_path}\n")

    # Check if files exist before attempting to load (redundant with Node.js check, but good for standalone testing)
    if not os.path.exists(new_df_path):
         sys.stderr.write(f"Error: new_df.csv not found at {new_df_path}\n")
         raise FileNotFoundError(new_df_path)
    if not os.path.exists(similarity_path):
         sys.stderr.write(f"Error: similarity.pkl not found at {similarity_path}\n")
         raise FileNotFoundError(similarity_path)


    new_df = pd.read_csv(new_df_path)
    with open(similarity_path, 'rb') as f:
        similarity = pickle.load(f)
    sys.stderr.write("Data and similarity matrix loaded successfully.\n")
    # Ensure the index of the dataframe is reset or aligned if necessary
    # For simple cases like this, reading from CSV usually maintains order
    # but double-checking the logic if issues arise is good practice.
    # new_df.reset_index(drop=True, inplace=True) # Add this if indices got messed up

except FileNotFoundError:
    # This error is caught if the specific data files are not found
    sys.stderr.write(f"Error: Required data files not found. Looked for: {new_df_path}, {similarity_path}\n")
    # Print JSON error message to stdout as expected by Node.js
    print(json.dumps({"error": "Required data files (new_df.csv or similarity.pkl) not found. Please run initial_processing.py first.", "message": "Data files missing."}))
    sys.exit(1) # Exit with an error code
except Exception as e:
    # Catch any other exceptions during loading
    sys.stderr.write(f"An error occurred loading data: {e}\n")
    # Print JSON error message to stdout
    print(json.dumps({"error": f"An error occurred loading data: {e}", "message": "Data loading failed."}))
    sys.exit(1) # Exit with an error code


# --- Recommendation Function ---
def recommend(title): # Renamed movie_title parameter to title for consistency with frontend
    sys.stderr.write(f"Attempting to recommend for title: '{title}'\n")

    # Find the index of the title
    # Use case-insensitive matching and strip whitespace for better robustness
    title_list = new_df['title'].str.lower().str.strip()
    title_cleaned = title.lower().strip()

    sys.stderr.write(f"Searching for cleaned title: '{title_cleaned}'\n")

    # Check if the title exists
    if title_cleaned not in title_list.values:
        sys.stderr.write(f"Title '{title}' not found in the database.\n")
        # Return an empty list and an error message in the expected JSON format
        return {"recommendations": [], "error": f"Title '{title}' not found in the database.", "message": "Title not found."}

    sys.stderr.write("Title found. Getting index...\n")
    # Get the index of the title
    try:
        # Use .index[0] to get the first match if there are duplicates (though title should be unique)
        title_index = title_list[title_list == title_cleaned].index[0]
        sys.stderr.write(f"Title index found: {title_index}\n")
    except IndexError:
         # This case should ideally be caught by the check above, but as a fallback
        sys.stderr.write(f"Error finding index for title '{title}'. This is unexpected after finding the title.\n")
        return {"recommendations": [], "error": f"Error finding index for title '{title}'.", "message": "Index lookup failed."}
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred during index lookup: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred during index lookup: {e}", "message": "Index lookup failed."}


    sys.stderr.write("Getting similarity scores...\n")
    # Get the similarity scores for this title
    try:
        distances = similarity[title_index]
        sys.stderr.write("Similarity scores retrieved.\n")
    except IndexError:
        sys.stderr.write(f"IndexError: title_index ({title_index}) is out of bounds for similarity matrix (shape {similarity.shape}). This indicates a data mismatch.\n")
        return {"recommendations": [], "error": f"Data mismatch error: Index {title_index} out of bounds for similarity matrix.", "message": "Data mismatch error."}
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred accessing similarity matrix: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred accessing similarity matrix: {e}", "message": "Similarity access failed."}


    sys.stderr.write("Sorting recommendations...\n")
    # Get the indices of the top 10 most similar titles (excluding itself)
    # enumerate creates (index, distance) pairs
    # sort by distance in descending order
    # [1:11] slices to get the top 10, skipping the first element (the title itself)
    try:
        recommended_indices = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:11] # Changed from 1:6 to 1:11
        sys.stderr.write(f"Top 10 indices found: {recommended_indices}\n")
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred during sorting recommendations: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred during sorting recommendations: {e}", "message": "Sorting failed."}


    sys.stderr.write("Fetching recommended titles...\n")
    recommended_titles = []
    try:
        for i in recommended_indices:
            # i is a tuple: (index, distance)
            # Get the title from new_df using the index
            recommended_titles.append(new_df.iloc[i[0]].title)
        sys.stderr.write("Recommended titles fetched.\n")
    except Exception as e:
        sys.stderr.write(f"An unexpected error occurred fetching recommended titles: {e}\n")
        return {"recommendations": [], "error": f"An unexpected error occurred fetching recommended titles: {e}", "message": "Fetching titles failed."}


    sys.stderr.write("Recommendation process completed successfully.\n")
    return {"recommendations": recommended_titles, "message": "Recommendations found."}

# --- Main Execution (when script is called) ---
if __name__ == "__main__":
    sys.stderr.write("Movie_recommender.py script started.\n")
    # Check if a title was provided as a command-line argument
    if len(sys.argv) > 1:
        input_title = sys.argv[1]
        sys.stderr.write(f"Received command line argument: '{input_title}'\n")
        # Call the recommend function
        result = recommend(input_title)
        # Print the result as a JSON string to standard output
        print(json.dumps(result))
        sys.stderr.write("Result printed to stdout.\n")
    else:
        # If no argument is provided, print an error message
        sys.stderr.write("Error: No title provided as a command-line argument.\n")
        # Print JSON error message to stdout
        print(json.dumps({"error": "No title provided. Usage: python Movie_recommender.py \"Title\"", "message": "No argument provided."}))
        sys.exit(1) # Exit with an error code

sys.stderr.write("Movie_recommender.py script finished.\n")
