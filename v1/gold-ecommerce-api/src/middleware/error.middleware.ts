// src/middleware/error.middleware.ts
import { Request, Response, NextFunction } from 'express'; // Import Express types
import { StatusCodes } from 'http-status-codes'; // Import HTTP status codes

/**
 * @interface CustomError
 * @extends Error
 * @description Defines a custom error interface to allow for
 * additional properties like `statusCode` and `status` for API responses.
 * @utility Standardizes error objects passed to the error handler.
 */
interface CustomError extends Error {
  statusCode?: number;
  status?: string;
  isOperational?: boolean; // Indicates if the error is operational (e.g., user input error)
}

/**
 * @function errorHandler
 * @description Centralized error handling middleware for the Express application.
 * This middleware catches errors passed via `next(error)` and sends a standardized
 * error response to the client. It differentiates between operational errors (expected)
 * and programming errors (unexpected, should not expose details).
 * @param {CustomError} err - The error object caught by Express (or explicitly passed to next).
 * @param {Request} req - The Express request object.
 * @param {Response} res - The Express response object.
 * @param {NextFunction} next - The Express next middleware function (not used in this final handler).
 * @security Prevents sensitive error details from being exposed to clients in production.
 * Ensures consistent error response formats.
 * @returns {void}
 */
export const errorHandler = (
  err: CustomError,
  req: Request,
  res: Response,
  next: NextFunction // next is required for Express error middleware signature, even if not used
) => {
  // Set default status code and message.
  // 500 Internal Server Error is the default for unexpected errors.
  let statusCode = err.statusCode || StatusCodes.INTERNAL_SERVER_ERROR;
  let message = err.message || 'Something went wrong!';
  let status = err.status || 'error';

  // Log the error for debugging purposes on the server-side.
  // In a real production environment, you would use a dedicated logging library (e.g., Winston, Morgan).
  console.error(`Error: ${statusCode} - ${message}`, err.stack);

  // In development, send more detailed error information for debugging.
  // In production, send a generic error message to prevent information leakage.
  if (process.env.NODE_ENV === 'development') {
    return res.status(statusCode).json({
      success: false,
      status: status,
      message: message,
      error: err, // Send full error object in development
      stack: err.stack, // Send stack trace in development
    });
  } else {
    // Production error handling:
    // For operational errors (e.g., expected invalid input from `app.all('*')`),
    // send the specific status code and message.
    if (err.isOperational) {
      return res.status(statusCode).json({
        success: false,
        status: status,
        message: message,
      });
    }

    // For programming errors (unexpected errors like database connection issues, bugs),
    // send a generic 500 error to prevent leaking sensitive information.
    return res.status(StatusCodes.INTERNAL_SERVER_ERROR).json({
      success: false,
      status: 'error',
      message: 'Something went wrong!', // Generic message
    });
  }
};
