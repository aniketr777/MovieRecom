import numpy as np
import pandas as pd
import ast
import pickle  # To save the similarity matrix
import os      # To create directories
import sys     # To write to stderr

# Get the directory of the current script
script_dir = os.path.dirname(__file__)

# Define paths relative to the script's directory
movies_csv_path = os.path.join(script_dir, '..', '..', 'data', 'movies.csv')
credits_csv_path = os.path.join(script_dir, '..', '..', 'data', 'credits.csv')
output_data_dir = os.path.join(script_dir, 'data')

# Create output data directory if it doesn't exist
if not os.path.exists(output_data_dir):
    os.makedirs(output_data_dir)
    sys.stderr.write(f"Created directory: {output_data_dir}\n")

sys.stderr.write("Attempting to load CSV files...\n")
try:
    movies = pd.read_csv(movies_csv_path)
    credits = pd.read_csv(credits_csv_path)
    sys.stderr.write("CSV files loaded successfully.\n")
except FileNotFoundError as e:
    sys.stderr.write(f"Error loading CSV files: {e}\n")
    sys.stderr.write("Please ensure movies.csv and credits.csv are in the ./data/ directory in the project root.\n")
    sys.exit(1)

# Merging\movies = movies.merge(credits, on='title')
sys.stderr.write(f"Merged dataframe shape: {movies.shape}\n")

movies = movies.merge(credits,on='title')
# Removing unnecessary columns
movies = movies[['id', 'title', 'overview', 'genres', 'keywords', 'cast', 'crew']]

# Handle missing values
sys.stderr.write("\nMissing values before dropping:\n")
sys.stderr.write(str(movies.isnull().sum()) + "\n")
movies.dropna(inplace=True)
sys.stderr.write("\nMissing values after dropping:\n")
sys.stderr.write(str(movies.isnull().sum()) + "\n")
sys.stderr.write(f"Dataframe shape after dropping NaNs: {movies.shape}\n")

sys.stderr.write(f"\nDuplicate rows: {movies.duplicated().sum()}\n")

# Helper functions
def convert(obj):
    l = []
    try:
        for i in ast.literal_eval(obj):
            l.append(i['name'])
    except (ValueError, SyntaxError):
        sys.stderr.write(f"Warning: Could not parse stringified list: {obj}\n")
        pass
    return l

def convertCast(obj):
    l = []
    counter = 0
    try:
        for i in ast.literal_eval(obj):
            if counter < 5:
                l.append(i['name'])
                counter += 1
            else:
                break
    except (ValueError, SyntaxError):
        sys.stderr.write(f"Warning: Could not parse stringified list for cast: {obj}\n")
        pass
    return l

def fetch_director(obj):
    l = []
    try:
        for i in ast.literal_eval(obj):
            if i['job'] == 'Director':
                l.append(i['name'])
                break
    except (ValueError, SyntaxError):
        sys.stderr.write(f"Warning: Could not parse stringified list for crew: {obj}\n")
        pass
    return l[0] if len(l) > 0 else None

sys.stderr.write("Applying conversion functions...\n")
movies['genres'] = movies['genres'].apply(convert)
movies['keywords'] = movies['keywords'].apply(convert)
movies['cast'] = movies['cast'].apply(convertCast)
movies['crew'] = movies['crew'].apply(fetch_director)
sys.stderr.write("Conversion functions applied.\n")

# Convert overview string to list of words
movies['overview'] = movies['overview'].apply(lambda x: x.split() if isinstance(x, str) else [])

# Remove spaces in names/genres/keywords
movies['genres'] = movies['genres'].apply(lambda x: [i.replace(" ", "") for i in x])
movies['keywords'] = movies['keywords'].apply(lambda x: [i.replace(" ", "") for i in x])
movies['cast'] = movies['cast'].apply(lambda x: [i.replace(" ", "") for i in x])
movies['crew'] = movies['crew'].apply(lambda x: [x.replace(" ", "")] if isinstance(x, str) else [])

# Combine relevant columns into 'tags'
sys.stderr.write("Combining tags...\n")
movies['tags'] = movies['overview'] + movies['genres'] + movies['keywords'] + movies['cast'] + movies['crew']
sys.stderr.write("Tags combined.\n")

# Create the new DataFrame
new_df = movies[['id', 'title', 'tags']].copy()
new_df['tags'] = new_df['tags'].apply(lambda x: " ".join(x) if isinstance(x, list) else x)

# Stemming
from nltk.stem.porter import PorterStemmer
ps = PorterStemmer()
new_df['tags'] = new_df['tags'].apply(lambda x: " ".join([ps.stem(i) for i in x.split()]) if isinstance(x, str) else "")

# Vectorization
from sklearn.feature_extraction.text import CountVectorizer
cv = CountVectorizer(max_features=5000, stop_words='english')
vec = cv.fit_transform(new_df['tags']).toarray()

# Cosine Similarity
from sklearn.metrics.pairwise import cosine_similarity as cos
similarity = cos(vec)

# Save data
sys.stderr.write(f"Saving data to {output_data_dir}...\n")
new_df.to_csv(os.path.join(output_data_dir, 'new_df.csv'), index=False)
with open(os.path.join(output_data_dir, 'similarity.pkl'), 'wb') as f:
    pickle.dump(similarity, f)
sys.stderr.write(f"Data saved.\n")

sys.stderr.write("Processing complete.\n")
