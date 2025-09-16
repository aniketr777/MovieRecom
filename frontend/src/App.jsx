import React, { useState } from "react";
import SearchBar from "./components/SearchBar";
import RecommendationsList from "./components/RecommendationsList";
import { getRecommendations } from "./api";
import "./index.css"; // Make sure you are importing your main CSS where Tailwind is imported

function App() {
  const [searchTitle, setSearchTitle] = useState(""); // State to remember the searched title
  const [searchType, setSearchType] = useState(""); // State to remember the searched type
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Updated handleSearch to accept both title and type
  const handleSearch = async (title, type) => {
    setSearchTitle(title); // Save the title being searched
    setSearchType(type); // Save the type being searched
    setLoading(true); // Start loading
    setError(null); // Clear any previous errors
    setRecommendations([]); // Clear previous recommendations

    try {
      // Pass both title and type to the API call
      const data = await getRecommendations(title, type);
      // Assuming the backend returns an array of movie/anime titles
      if (Array.isArray(data)) {
        // Limit to the first 10 recommendations
        setRecommendations(data.slice(0, 10));
      } else {
        // Handle unexpected response format
        setError("Received an unexpected response from the server.");
        console.error("Unexpected response:", data);
      }
    } catch (err) {
      // Handle errors from the API call
      const errorMessage =
        err.response && err.response.data && err.response.data.error
          ? err.response.data.error // Use backend error message if available
          : err.message ||
            "An unknown error occurred while fetching recommendations."; // Fallback

      setError(errorMessage);
      console.error(err); // Log the full error
    } finally {
      setLoading(false); // End loading regardless of success or failure
    }
  };

  return (
    // Use Tailwind classes for overall page layout and styling
    <div className="container mx-auto px-4 py-8 min-h-screen bg-gray-100">
      {/* Tailwind classes for header */}
      <header className="text-4xl font-bold text-center text-gray-800 mb-8">
        Movie & Anime Recommendation System
      </header>
      <main className="bg-white p-6 rounded-lg shadow-lg">
        {" "}
        {/* Add padding, rounded corners, shadow */}
        {/* Pass the handleSearch function down */}
        <SearchBar onSearch={handleSearch} />
        {/* Tailwind classes for messages */}
        {loading && (
          <p className="text-center text-blue-600 mt-4">
            Loading recommendations...
          </p>
        )}
        {/* Tailwind classes for error message */}
        {error && (
          <p className="text-center text-red-500 mt-4">Error: {error}</p>
        )}
        {!loading && !error && recommendations.length > 0 && (
          // Pass the recommendations array down
          <RecommendationsList movies={recommendations} />
        )}
        {!loading &&
          !error &&
          recommendations.length === 0 &&
          searchTitle &&
          !error && (
            // Only show 'No recommendations' if a search was performed and no results came back
            <p className="text-center text-gray-600 mt-4">
              No recommendations found for "{searchTitle}" ({searchType}).
            </p>
          )}
      </main>
    </div>
  );
}

export default App;
