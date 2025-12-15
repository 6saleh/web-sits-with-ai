// src/utils/sendResponse.ts
import { Response } from 'express'; // Import Response type from Express
import { StatusCodes } from 'http-status-codes'; // Import HTTP status codes

/**
 * @interface ApiResponse
 * @description Defines a consistent structure for API responses.
 * @property {boolean} success - Indicates if the operation was successful.
 * @property {string} [message] - An optional message describing the outcome.
 * @property {T} [data] - Optional data payload to be sent with the response.
 * @property {object} [error] - Optional error object in case of failure (for specific use cases, though error.middleware handles most).
 * @utility Provides a standardized contract for API responses, aiding front-end consumption.
 */
interface ApiResponse<T = any> {
  success: boolean;
  message?: string;
  data?: T;
  error?: object;
}

/**
 * @function sendResponse
 * @description A utility function to send standardized JSON responses.
 * @param {Response} res - The Express response object.
 * @param {StatusCodes} statusCode - The HTTP status code for the response (e.g., 200, 201, 400).
 * @param {ApiResponse<T>} payload - The response payload containing success status, message, and data.
 * @security Consistent response formatting helps prevent information leakage from varied error messages.
 * Using specific status codes aids proper client-side error handling.
 * @returns {void}
 */
export const sendResponse = <T>(
  res: Response,
  statusCode: StatusCodes,
  payload: ApiResponse<T>
): void => {
  // Set the HTTP status code and send the JSON payload.
  res.status(statusCode).json(payload);
};
