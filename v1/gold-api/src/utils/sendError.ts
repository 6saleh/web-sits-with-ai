// utils/sendResponse.ts
import { Response } from "express";

interface IApiResponse<T> {
  success: boolean;
  message: string;
  data?: T;
  statusCode?: number;
}

interface IErrorResponse {
  statusCode?: number;
  message: string;
  error?: unknown;
}

export const sendError = (
  res: Response,
  { message, error, statusCode = 500 }: IErrorResponse
): Response => {
  return res.status(statusCode).json({
    success: false,
    message,
    error,
  });
};
export const sendResponse = <T>(
  res: Response,
  { success, message, data, statusCode = 200 }: IApiResponse<T>
): Response => {
  return res.status(statusCode).json({
    success,
    message,
    data,
  });
};

