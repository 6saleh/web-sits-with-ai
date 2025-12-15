// src/utils/response.ts
import { Response } from "express";

// ✅ دالة إرسال رد ناجح
export const sendSuccessResponse = (
  res: Response,
  data: any,
  message = "تم بنجاح",
  statusCode = 200
) => {
  return res.status(statusCode).json({
    success: true,
    message,
    data,
  });
};

// ❌ دالة إرسال خطأ موحد
export const sendErrorResponse = (
  res: Response,
  error: any,
  statusCode = 500
) => {
  return res.status(statusCode).json({
    success: false,
    message: error.message || "حدث خطأ غير متوقع",
    error: process.env.NODE_ENV === "development" ? error : undefined,
  });
};

