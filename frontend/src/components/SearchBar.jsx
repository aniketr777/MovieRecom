import React, { useState, useEffect, useRef } from "react";
import { getSuggestions } from "../api";

function SearchBar({ onSearch }) {
  const [title, setTitle] = useState("");
  // State to hold the selected content type (default to 'movie')
  const [contentType, setContentType] = useState("movie");
  const [suggestions, setSuggestions] = useState([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const wrapperRef = useRef(null);

  useEffect(() => {
    // Click outside to close suggestions
    function handleClickOutside(event) {
      if (wrapperRef.current && !wrapperRef.current.contains(event.target)) {
        setShowSuggestions(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [wrapperRef]);

  // Debounce search
  useEffect(() => {
    const delayDebounceFn = setTimeout(async () => {
      if (title.trim()) {
        const results = await getSuggestions(title, contentType);
        setSuggestions(results);
        setShowSuggestions(true);
      } else {
        setSuggestions([]);
        setShowSuggestions(false);
      }
    }, 300);

    return () => clearTimeout(delayDebounceFn);
  }, [title, contentType]);

  const handleInputChange = (event) => {
    setTitle(event.target.value);
  };

  const handleTypeChange = (event) => {
    setContentType(event.target.value);
    setTitle(""); // Clear title when switching type
    setSuggestions([]);
  };

  const handleSearchClick = () => {
    if (title.trim()) {
      onSearch(title.trim(), contentType);
      setShowSuggestions(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    setTitle(suggestion);
    onSearch(suggestion, contentType);
    setShowSuggestions(false);
  };

  const handleKeyPress = (event) => {
    if (event.key === "Enter") {
      handleSearchClick();
    }
  };

  return (
    // Use Tailwind classes for styling
    <div
      ref={wrapperRef}
      className="flex flex-col sm:flex-row items-center justify-center mb-6 space-y-4 sm:space-y-0 sm:space-x-4 relative"
    >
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

      {/* Search Input Container */}
      <div className="relative w-full sm:w-auto">
        <input
          type="text"
          placeholder={`Enter ${contentType} title`} // Dynamic placeholder
          value={title}
          onChange={handleInputChange}
          onKeyPress={handleKeyPress}
          onFocus={() => title.trim() && setShowSuggestions(true)}
          // Tailwind classes for input appearance
          className="px-4 py-2 text-base border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 w-full sm:w-64"
        />
        {/* Suggestions Dropdown */}
        {showSuggestions && suggestions.length > 0 && (
          <ul className="absolute z-10 w-full bg-white border border-gray-300 rounded-md shadow-lg max-h-60 overflow-auto mt-1">
            {suggestions.map((suggestion, index) => (
              <li
                key={index}
                onClick={() => handleSuggestionClick(suggestion)}
                className="px-4 py-2 hover:bg-gray-100 cursor-pointer text-left"
              >
                {suggestion}
              </li>
            ))}
          </ul>
        )}
      </div>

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
