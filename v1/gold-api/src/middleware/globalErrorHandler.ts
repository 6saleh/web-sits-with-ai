// middlewares/globalErrorHandler.ts
import { Request, Response, NextFunction } from "express";
import { sendError } from "../utils/sendError";

// 👇 يمكنك لاحقًا تعريف نوع Error خاص بك لو أردت
export const globalErrorHandler = (
  err: any,
  req: Request,
  res: Response,
  next: NextFunction
) => {
  // رسالة افتراضية
  const statusCode = err.statusCode || 500;
  const message = err.message || "❌ خطأ غير متوقع في الخادم";

  // استخدم sendError لعرض الرد بشكل موحد
  sendError(res, {
    statusCode,
    message,
    error: process.env.NODE_ENV === "development" ? err : undefined,
  });
};

