import React, { useState } from "react";

function SearchBar({ onSearch }) {
  const [title, setTitle] = useState("");
  // State to hold the selected content type (default to 'movie')
  const [contentType, setContentType] = useState("movie");

  const handleInputChange = (event) => {
    setTitle(event.target.value);
  };

  const handleTypeChange = (event) => {
    setContentType(event.target.value);
  };

  const handleSearchClick = () => {
    if (title.trim()) {
      // Prevent searching for empty title
      // Pass both the title and the selected content type to the parent component
      onSearch(title.trim(), contentType);
    }
  };

  const handleKeyPress = (event) => {
    if (event.key === "Enter") {
      handleSearchClick();
    }
  };

  return (
    // Use Tailwind classes for styling
    <div className="flex flex-col sm:flex-row items-center justify-center mb-6 space-y-4 sm:space-y-0 sm:space-x-4">
      {/* Content Type Selector */}
      <div>
        <label htmlFor="contentType" className="mr-2 text-gray-700">
          Type:
        </label>
        <select
          id="contentType"
          value={contentType}
          onChange={handleTypeChange}
          className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="movie">Movie</option>
          <option value="anime">Anime</option>
        </select>
      </div>

      {/* Search Input */}
      <input
        type="text"
        placeholder={`Enter ${contentType} title`} // Dynamic placeholder
        value={title}
        onChange={handleInputChange}
        onKeyPress={handleKeyPress}
        // Tailwind classes for input appearance
        className="px-4 py-2 text-base border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 w-full sm:w-auto"
      />

      {/* Search Button */}
      <button
        onClick={handleSearchClick}
        // Tailwind classes for button appearance
        className="px-4 py-2 text-base bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 w-full sm:w-auto"
      >
        Get Recommendations
      </button>
    </div>
  );
}

export default SearchBar;
