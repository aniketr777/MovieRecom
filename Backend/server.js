const express = require("express");
const cors = require("cors");
const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");
const csv = require("csv-parser"); // Import csv-parser

const app = express();
const port = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json());

// Load data into memory for suggestions
let movieTitles = [];
let animeTitles = [];

const loadData = () => {
  const movieDataPath = path.join(
    __dirname,
    "python_script",
    "data",
    "new_df.csv"
  );
  const animeDataPath = path.join(
    __dirname,
    "python_script",
    "data",
    "anime_new_df.csv"
  );

  // Load Movies
  if (fs.existsSync(movieDataPath)) {
    fs.createReadStream(movieDataPath)
      .pipe(csv())
      .on("data", (row) => {
        if (row.title) movieTitles.push(row.title);
      })
      .on("end", () => {
        console.log(`Loaded ${movieTitles.length} movie titles for suggestions.`);
      });
  } else {
    console.error("Movie data file not found:", movieDataPath);
  }

  // Load Anime
  if (fs.existsSync(animeDataPath)) {
    fs.createReadStream(animeDataPath)
      .pipe(csv())
      .on("data", (row) => {
        if (row.title) animeTitles.push(row.title);
      })
      .on("end", () => {
        console.log(`Loaded ${animeTitles.length} anime titles for suggestions.`);
      });
  } else {
    console.error("Anime data file not found:", animeDataPath);
  }
};

loadData();

// API Endpoint for Suggestions
app.get("/api/suggestions", (req, res) => {
  const { query, type } = req.query;

  if (!query) {
    return res.json([]);
  }

  const lowerQuery = query.toLowerCase();
  let suggestions = [];

  if (type === "movie") {
    suggestions = movieTitles
      .filter((title) => title.toLowerCase().includes(lowerQuery))
      .slice(0, 10); // Limit to top 10
  } else if (type === "anime") {
    suggestions = animeTitles
      .filter((title) => title.toLowerCase().includes(lowerQuery))
      .slice(0, 10); // Limit to top 10
  }

  res.json(suggestions);
});

// API Endpoint for Recommendations
app.get("/api/recommendations", (req, res) => {
  const title = req.query.title;
  const type = req.query.type;

  // Validate required parameters
  if (!title || !type) {
    return res.status(400).json({
      error:
        "Title and type are required as query parameters (e.g., ?title=Avatar&type=movie)",
    });
  }

  console.log(
    `Received request for recommendations for: "${title}" (Type: ${type})`
  );

  let pythonScriptFileName;
  let requiredDataFiles = [];
  let dataFilesExist = true;

  const scriptDir = path.join(__dirname, "python_script");
  const dataDir = path.join(scriptDir, "data");

  if (type === "movie") {
    pythonScriptFileName = "Movie_recommender.py";
    requiredDataFiles = [
      path.join(dataDir, "new_df.csv"),
      path.join(dataDir, "similarity.pkl"),
    ];
  } else if (type === "anime") {
    pythonScriptFileName = "anime_recommender.py";
    requiredDataFiles = [
      path.join(dataDir, "anime_new_df.csv"),
      path.join(dataDir, "anime_similarity.pkl"),
    ];
  } else {
    return res.status(400).json({
      error: 'Invalid content type specified. Must be "movie" or "anime".',
    });
  }

  const pythonScriptPath = path.join(scriptDir, pythonScriptFileName);

  for (const filePath of requiredDataFiles) {
    if (!fs.existsSync(filePath)) {
      console.error(`Required data file not found: ${filePath}`);
      dataFilesExist = false;
      break;
    }
  }

  if (!dataFilesExist) {
    return res.status(500).json({
      error: `Required data files for type "${type}" not found. Please run the initial processing script for ${type}.`,
    });
  }

  if (!fs.existsSync(pythonScriptPath)) {
    console.error(`Python script not found: ${pythonScriptPath}`);
    return res.status(500).json({
      error: `Python script not found for type "${type}". Expected at: ${pythonScriptPath}`,
    });
  }

  let recommendationsOutput = "";
  let errorOutput = "";

  console.log(`Spawning Python process: python ${pythonScriptPath} "${title}"`);
  const pythonProcess = spawn("python", [pythonScriptPath, title]);

  pythonProcess.stdout.on("data", (data) => {
    recommendationsOutput += data.toString();
  });

  pythonProcess.stderr.on("data", (data) => {
    errorOutput += data.toString();
  });

  pythonProcess.on("close", (code) => {
    console.log(`Python script exited with code ${code}`);
    if (code !== 0) {
      return res.status(500).json({
        error: "Python script failed",
        details: errorOutput || "No error output from script.",
        stdout: recommendationsOutput,
      });
    }

    try {
      const result = JSON.parse(recommendationsOutput);

      if (result.error) {
        console.error(
          "Python script returned application error:",
          result.error
        );
        return res
          .status(
            result.message && result.message.includes("not found") ? 404 : 500
          )
          .json({
            error: result.error,
            message: result.message,
            stdout: recommendationsOutput,
            stderr: errorOutput,
          });
      }
      if (result.message) {
        console.log("Python script message:", result.message);
      }

      if (Array.isArray(result.recommendations)) {
        res.json(result.recommendations);
      } else {
        console.error(
          "Python script did not return an array of recommendations in the expected format:",
          result
        );
        res.status(500).json({
          error: "Invalid data format from recommendation engine.",
          details: result,
          stdout: recommendationsOutput,
          stderr: errorOutput,
        });
      }
    } catch (parseError) {
      console.error("Failed to parse JSON output from Python:", parseError);
      res.status(500).json({
        error: "Failed to parse response from recommendation engine",
        details: parseError.message,
        stdout: recommendationsOutput,
        stderr: errorOutput,
      });
    }
  });

  pythonProcess.on("error", (err) => {
    console.error("Failed to start Python process:", err);
    res.status(500).json({
      error: "Failed to start recommendation engine process",
      details: err.message,
      command: `python ${pythonScriptPath} "${title}"`,
    });
  });
});

app.get("/", (req, res) => {
  res.send("Movie and Anime Recommendation Backend is running!");
});

app.listen(port, () => {
  console.log(`Backend server listening at http://localhost:${port}`);
});
