// src/middleware/rateLimit.middleware.ts
import rateLimit from 'express-rate-limit';

// ⚠️ يمكن تعديل الأرقام حسب الحاجة
export const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 دقيقة
  max: 5, // الحد الأقصى 5 محاولات خلال 15 دقيقة
  message: {
    msg: 'تم تجاوز عدد المحاولات المسموح بها. يرجى المحاولة لاحقًا.',
  },
  standardHeaders: true, // يعرض معلومات الحد في headers
  legacyHeaders: false,
});

export const registerLimiter = rateLimit({
  windowMs: 60 * 60 * 1000, // 1 ساعة
  max: 10, // أقصى عدد تسجيلات مسموحة من IP واحد
  message: {
    msg: 'لقد قمت بمحاولات تسجيل كثيرة. حاول مرة أخرى لاحقًا.',
  },
  standardHeaders: true,
  legacyHeaders: false,
});

