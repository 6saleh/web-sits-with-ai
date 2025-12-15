// src/middleware/validation.middleware.ts
import { body, validationResult } from 'express-validator';
import { Request, Response, NextFunction } from 'express';

// دالة لإرجاع الأخطاء بشكل موحد
const returnValidationErrors = (req: Request, res: Response, next: NextFunction) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    const formattedErrors = errors.array().map(err => {
      if ('param' in err && 'location' in err) {
        return {
          msg: err.msg,
          param: err.param,
          location: err.location,
        };
      }
      return { msg: err.msg };
    });

    return res.status(400).json({ errors: formattedErrors });
  }
  next();
};

// ✅ فحص بيانات التسجيل
export const validateRegister = [
  body('name')
    .notEmpty().withMessage('الاسم مطلوب'),

  body('email')
    .isEmail().withMessage('البريد الإلكتروني غير صالح'),

  body('password')
    .isLength({ min: 8 }).withMessage('كلمة المرور يجب أن تكون 8 أحرف على الأقل')
    .matches(/[A-Z]/).withMessage('كلمة المرور يجب أن تحتوي على حرف كبير'),

  returnValidationErrors
];

// ✅ فحص بيانات تسجيل الدخول
export const validateLogin = [
  body('email')
    .isEmail().withMessage('يرجى إدخال بريد إلكتروني صالح'),

  body('password')
    .notEmpty().withMessage('كلمة المرور مطلوبة'),

  returnValidationErrors
];

// ✅ فحص بيانات تحديث الملف الشخصي
export const validateProfileUpdate = [
  body('name')
    .notEmpty().withMessage('الاسم مطلوب')
    .isLength({ min: 3 }).withMessage('الاسم يجب أن يحتوي على 3 أحرف على الأقل'),

  body('email')
    .notEmpty().withMessage('البريد الإلكتروني مطلوب')
    .isEmail().withMessage('يرجى إدخال بريد إلكتروني صالح'),

  returnValidationErrors
];

