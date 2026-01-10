import axios from "axios";

// Determine the backend URL using Vite's import.meta.env
// Vite prefixes custom environment variables with VITE_
// We'll look for VITE_BACKEND_URL
const API_URL = import.meta.env.VITE_BACKEND_URL || "http://localhost:5000";

export const getRecommendations = async (title, type) => {
  if (!title) {
    throw new Error("Title cannot be empty");
  }
  if (!type) {
    throw new Error("Content type cannot be empty");
  }

  try {
    // Send both title and type as query parameters
    const response = await axios.get(`${API_URL}/api/recommendations`, {
      params: {
        title: title,
        type: type, // 'movie' or 'anime'
      },
    });
    // Axios automatically parses JSON response into response.data
    return response.data; // Should be an array of recommended titles
  } catch (error) {
    console.error(
      "Error fetching recommendations:",
      error.response ? error.response.data : error.message
    );
    // Rethrow the error to be handled by the component
    throw error;
  }
};

export const getSuggestions = async (query, type) => {
  if (!query) return [];

  try {
    const response = await axios.get(`${API_URL}/api/suggestions`, {
      params: { query, type },
    });
    return response.data;
  } catch (error) {
    console.error("Error fetching suggestions:", error);
    return [];
  }
};
