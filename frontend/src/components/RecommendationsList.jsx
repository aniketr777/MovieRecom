import React from "react";

function RecommendationsList({ movies }) {
  if (!movies || movies.length === 0) {
    return null; // Don't render anything if there are no movies
  }

  return (
    // Use Tailwind classes for styling
    <div className="mt-8">
      {/* Tailwind classes for heading */}
      <h2 className="text-2xl font-semibold mb-4 text-gray-800">
        Recommended Titles:
      </h2>
      {/* Tailwind classes for list */}
      {/* Use grid for a potentially multi-column layout on larger screens */}
      <ul className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {movies.map((movie, index) => (
          // Tailwind classes for list items (add some styling for better appearance)
          <li
            key={index}
            className="bg-gray-50 p-4 rounded-md shadow-sm text-gray-800 hover:bg-gray-100 transition duration-200"
          >
            {/* Display index + 1 for a numbered list */}
            <span className="font-bold mr-2">{index + 1}.</span>
            {movie}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default RecommendationsList;
