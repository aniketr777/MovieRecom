const express = require("express");
const cors = require("cors");
const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs"); // Import the file system module

const app = express();
const port = process.env.PORT || 5000; // Use environment variable for port or default to 5000

// Middleware
app.use(cors()); // Allow cross-origin requests from your frontend
app.use(express.json()); // For parsing application/json

// API Endpoint for Recommendations
app.get("/api/recommendations", (req, res) => {
  const title = req.query.title;
  const type = req.query.type; // Get the type from the frontend

  // Validate required parameters
  if (!title || !type) {
    return res
      .status(400)
      .json({
        error:
          "Title and type are required as query parameters (e.g., ?title=Avatar&type=movie)",
      });
  }

  console.log(
    `Received request for recommendations for: "${title}" (Type: ${type})`
  );

  let pythonScriptFileName; // Just the file name
  let requiredDataFiles = []; // List of data files needed for the selected type
  let dataFilesExist = true; // Assume data files exist initially

  // Determine which Python script and data files are needed based on type
  // __dirname here points to the directory containing server.js (i.e., backend/)
  const scriptDir = path.join(__dirname, "python_script"); // Path to the python_script directory within backend
  const dataDir = path.join(scriptDir, "data"); // Path to the data directory inside python_script

  if (type === "movie") {
    pythonScriptFileName = "Movie_recommender.py"; // Movie Movie_recommender script file name
    requiredDataFiles = [
      path.join(dataDir, "new_df.csv"),
      path.join(dataDir, "similarity.pkl"),
    ];
  } else if (type === "anime") {
    // --- Define path to your anime recommendation script and data files ---
    pythonScriptFileName = "anime_recommender.py"; // Anime Movie_recommender script file name
    requiredDataFiles = [
      path.join(dataDir, "anime_new_df.csv"), // Path to the processed anime dataframe
      path.join(dataDir, "anime_similarity.pkl"), // Path to the anime similarity matrix
    ];
    // IMPORTANT: Ensure anime_recommender.py exists and you have run
    // anime_initial_processing.py to create these data files.
  } else {
    // Handle invalid type
    return res
      .status(400)
      .json({
        error: 'Invalid content type specified. Must be "movie" or "anime".',
      });
  }

  const pythonScriptPath = path.join(scriptDir, pythonScriptFileName); // Full path to the Python script

  // Check if the required data files exist
  for (const filePath of requiredDataFiles) {
    if (!fs.existsSync(filePath)) {
      console.error(`Required data file not found: ${filePath}`);
      dataFilesExist = false;
      break; // Stop checking if one file is missing
    }
  }

  if (!dataFilesExist) {
    return res
      .status(500)
      .json({
        error: `Required data files for type "${type}" not found. Please run the initial processing script for ${type}.`,
      });
  }

  // Check if the Python script file actually exists
  if (!fs.existsSync(pythonScriptPath)) {
    console.error(`Python script not found: ${pythonScriptPath}`);
    return res
      .status(500)
      .json({
        error: `Python script not found for type "${type}". Expected at: ${pythonScriptPath}`,
      });
  }

  // Declare variables here so they are accessible in the callbacks
  let recommendationsOutput = ""; // Collect stdout from Python script
  let errorOutput = ""; // Collect stderr from Python script

  // Spawn the Python process
  // Make sure 'python' command points to your Python interpreter
  // Pass the title as a command-line argument to the Python script
  console.log(`Spawning Python process: python ${pythonScriptPath} "${title}"`);
  const pythonProcess = spawn("python", [pythonScriptPath, title]);

  // Collect data from Python script's stdout
  pythonProcess.stdout.on("data", (data) => {
    recommendationsOutput += data.toString();
  });

  // Collect data from Python script's stderr (for debugging)
  pythonProcess.stderr.on("data", (data) => {
    errorOutput += data.toString();
  });

  // Handle process close event
  pythonProcess.on("close", (code) => {
    console.log(`Python script exited with code ${code}`);
    console.log("Raw Python stdout:\n", recommendationsOutput); // Log stdout regardless
    console.log("Raw Python stderr:\n", errorOutput); // Log stderr regardless

    if (code !== 0) {
      // If the script exited with an error code, send the stderr content
      return res.status(500).json({
        error: "Python script failed",
        details: errorOutput || "No error output from script.",
        stdout: recommendationsOutput, // Include stdout for debugging
      });
    }

    try {
      // Attempt to parse the JSON output from the Python script (which should be on stdout)
      // The Python script is expected to print a JSON object like { "recommendations": [...], "message": "..." }
      const result = JSON.parse(recommendationsOutput);

      // Check if the Python script returned an error message within the JSON structure
      if (result.error) {
        console.error(
          "Python script returned application error:",
          result.error
        );
        // Return 404 if the message indicates the title wasn't found
        return res
          .status(
            result.message && result.message.includes("not found") ? 404 : 500
          )
          .json({
            error: result.error,
            message: result.message,
            stdout: recommendationsOutput, // Include stdout for context
            stderr: errorOutput, // Include stderr for context
          });
      }
      if (result.message) {
        console.log("Python script message:", result.message);
      }

      // Send the array of recommendations back to the client
      // Ensure the Python script outputs an object with a 'recommendations' key containing the array
      if (Array.isArray(result.recommendations)) {
        res.json(result.recommendations); // Send only the array of titles
      } else {
        console.error(
          "Python script did not return an array of recommendations in the expected format:",
          result
        );
        res.status(500).json({
          error: "Invalid data format from recommendation engine.",
          details: result, // Send the raw result for debugging
          stdout: recommendationsOutput,
          stderr: errorOutput,
        });
      }
    } catch (parseError) {
      console.error("Failed to parse JSON output from Python:", parseError);
      console.error("Raw Python stdout:\n", recommendationsOutput);
      console.error("Raw Python stderr:\n", errorOutput);
      // Send a 500 error indicating a parsing issue
      res.status(500).json({
        error: "Failed to parse response from recommendation engine",
        details: parseError.message,
        stdout: recommendationsOutput, // Include raw stdout for debugging
        stderr: errorOutput, // Include raw stderr for debugging
      });
    }
  });

  // Handle process error event (e.g., Python executable not found, script path is wrong, permissions)
  pythonProcess.on("error", (err) => {
    console.error("Failed to start Python process:", err);
    res.status(500).json({
      error: "Failed to start recommendation engine process",
      details: err.message,
      command: `python ${pythonScriptPath} "${title}"`, // Show the command attempted
    });
  });
});

// Simple root endpoint
app.get("/", (req, res) => {
  res.send("Movie and Anime Recommendation Backend is running!");
});

// Start the server
app.listen(port, () => {
  console.log(`Backend server listening at http://localhost:${port}`);
});
