// src/index.ts
import dotenv from 'dotenv'; // Import dotenv to load environment variables from .env file
import app from './app'; // Import the Express application instance from app.ts
import { connectDB } from './config/database'; // Import the database connection function

dotenv.config(); // Load environment variables from .env file. This should be called as early as possible.

// Define the port the server will listen on. Prioritize PORT from environment variables,
// otherwise default to 5000.
const PORT = process.env.PORT || 5000;

/**
 * @function startServer
 * @description Connects to the database and then starts the Express server.
 * @returns {Promise<void>} A promise that resolves when the server starts.
 * @security This function centralizes server startup. Ensure database connection errors are handled.
 */
const startServer = async () => {
  try {
    // Attempt to connect to the database. This is a critical step;
    // the server should not start if the database connection fails.
    await connectDB();
    console.log('✅ Database connected successfully.'); // Log successful database connection

    // Start the Express server and listen on the specified port.
    app.listen(PORT, () => {
      console.log(`🚀 Server running on port ${PORT} in ${process.env.NODE_ENV} mode`); // Log server startup message
    });
  } catch (error: any) {
    // If there's an error connecting to the database or starting the server,
    // log the error and exit the process. This prevents the application from
    // running in an unfunctional state.
    console.error(`❌ Server startup error: ${error.message}`); // Log the error message
    process.exit(1); // Exit the Node.js process with a non-zero code to indicate an error
  }
};

startServer(); // Call the function to start the server
