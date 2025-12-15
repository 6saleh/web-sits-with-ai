export const JWT_SECRET = process.env.JWT_SECRET!;
// ✅ التعديل هنا: نستخدم تأكيد النوع 'as string' مباشرة على القيمة
// هذا يخبر TypeScript أننا متأكدون بأن هذه السلسلة صالحة لـ expiresIn
export const JWT_EXPIRES_IN = (process.env.JWT_EXPIRES_IN || '1d') as string;
