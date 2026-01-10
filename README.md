# Movie & Anime Recommendation System

A web application that provides personalized recommendations for movies and anime based on content similarity. It features a search bar with real-time autocomplete suggestions.

## Features

-   **Movie Recommendations:** Get recommendations based on a selected movie.
-   **Anime Recommendations:** Get recommendations based on a selected anime series/movie.
-   **Search with Autocomplete:** Real-time search suggestions as you type for both movies and anime.
-   **Content-Based Filtering:** Uses Python and Scikit-learn (Cosine Similarity) to find similar content based on tags, genres, and descriptions.
-   **Modern UI:** Built with React and Tailwind CSS for a clean and responsive user interface.

## Known Limitations & Architecture Note

> [!IMPORTANT]
> **Performance Warning:** The current implementation spawns a new Python process for every recommendation request. This requires loading the trained machine learning models from disk into memory for *each* user interaction.
>
> -   **Movies:** Loads ~184MB. Delays are minor (1-3 seconds).
> -   **Anime:** Loads ~1.7GB. **Expect significant lag (10-30+ seconds)** when requesting anime recommendations.

**Future Optimization:** 
To resolve this latency, the architecture should be upgraded to run the Python engine as a **persistent service** (e.g., using Flask or FastAPI). This would allow the models to be loaded once at startup, serving subsequent requests instantly. The current implementation was chosen for simplicity in setup.

## Tech Stack

### Frontend
-   **React** (Vite)
-   **Tailwind CSS**
-   **Axios** for API requests

### Backend
-   **Node.js** & **Express**
-   **csv-parser** for fast data loading
-   **Child Process** to interface with Python scripts

### Recommendation Engine (Data Science)
-   **Python**
-   **Pandas** for data manipulation
-   **Scikit-learn** for vectorization and similarity calculation
-   **NLTK** for text processing

## Setup & Installation

### Prerequisites
-   Node.js installed
-   Python installed (with pip)

### 1. Clone the Repository
```bash
git clone <repository-url>
cd MovieRecom
```

### 2. Backend Setup
Navigate to the `Backend` directory:
```bash
cd Backend
```

Install Node.js dependencies:
```bash
npm install
```

Install Python dependencies:
```bash
pip install pandas numpy scikit-learn nltk
```
*(Note: Ensure you have the required data files `new_df.csv`, `similarity.pkl`, etc. in `python_script/data/`)*

Start the backend server:
```bash
node server.js
# or use nodemon for development
npm run dev
```
The server will run on `http://localhost:5000`.

### 3. Frontend Setup
Navigate to the `frontend` directory:
```bash
cd ../frontend
```

Install dependencies:
```bash
npm install
```

Start the development server:
```bash
npm run dev
```
The application will be accessible at `http://localhost:5173` (or the port shown in your terminal).

## Usage
1.  Open the application in your browser.
2.  Select "Movie" or "Anime" from the dropdown.
3.  Type a title in the search bar. Use the suggestions to find the exact title.
4.  Click "Get Recommendations" to see similar content.

## Project Structure
-   `/Backend`: Express server and Python scripts.
    -   `/python_script`: logic for generating recommendations.
    -   `/python_script/data`: CSV and Pickle files for the models.
-   `/frontend`: React application source code.
