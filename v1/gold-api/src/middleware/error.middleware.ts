import { Request, Response, NextFunction } from "express";
import { sendError } from "../utils/sendError";

// 👇 تعريف الشكل العام لخطأ مخصص
export interface CustomError extends Error {
  statusCode?: number;
  status?: string;
  isOperational?: boolean;
}

export const globalErrorHandler = (
  err: CustomError,
  req: Request,
  res: Response,
  next: NextFunction
) => {
  // ✅ إعدادات افتراضية للخطأ إن لم تُحدد
  const statusCode = err.statusCode || 500;
  const message = err.message || "حدث خطأ غير متوقع في الخادم";

  sendError(res, {
    statusCode,
    message,
    error: process.env.NODE_ENV === "development" ? err : undefined,
  });
};

