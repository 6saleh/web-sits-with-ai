// src/config/database.ts
import { PrismaClient } from '@prisma/client'; // Import PrismaClient from the Prisma generated client

// Create a new instance of PrismaClient.
// This client is used to interact with your database.
const prisma = new PrismaClient();

/**
 * @function connectDB
 * @description Asynchronously connects to the database using Prisma.
 * @returns {Promise<void>} A promise that resolves if the connection is successful,
 * or rejects if there's an error during connection.
 * @security Database connection should be robust and handle failures gracefully.
 * Prisma handles connection pooling and re-tries automatically, but initial
 * connection errors must be caught.
 */
export const connectDB = async (): Promise<void> => {
  try {
    // Connect to the database. This method attempts to connect and
    // validates the database connection using the configured DATABASE_URL.
    await prisma.$connect();
    // No console.log here as the index.ts will log success,
    // keeping this file focused on connection logic.
  } catch (error: any) {
    // If the connection fails, log the specific error.
    // This is crucial for debugging database connectivity issues.
    console.error(`🔴 Database connection error: ${error.message}`);
    // Re-throw the error so that the calling function (startServer in index.ts)
    // can catch it and decide whether to exit the application.
    throw error;
  }
};

/**
 * @description Exports the PrismaClient instance.
 * This instance will be used across the application to perform database operations.
 * @importance Reusing a single PrismaClient instance (or connecting it correctly)
 * is crucial for performance and connection management.
 */
export { prisma };
