import { Request, Response, NextFunction } from 'express';
import jwt, { Secret } from 'jsonwebtoken';
import { pool } from "../config/database";
import { JwtPayload } from "../tyeps/user.types";



// ✅ توسيع نوع Request ليشمل المستخدم
export interface AuthenticatedRequest extends Request {
  user?: JwtPayload;
}

// ✅ استخراج التوكن من الهيدر بطريقة آمنة
export const getTokenFromHeader = (req: Request): string | null => {
  const authHeader = req.headers['authorization'];
  console.log("🔍 Authorization Header:", authHeader);
  if (!authHeader || !authHeader.startsWith('Bearer ')) return null;
  console.log("❌ لا يوجد توكن في الهيدر");
  return authHeader.split(' ')[1];
};



export const protect = async (req: AuthenticatedRequest, res: Response, next: NextFunction) => {
  try {
    const token = getTokenFromHeader(req);
    if (!token) {
      return res.status(401).json({ message: "غير مصرح. لا يوجد توكن." });
    }

    const secret = process.env.JWT_SECRET!;
    const decoded = jwt.verify(token, secret) as JwtPayload;

    // ✅ جلب المستخدم مباشرة من قاعدة البيانات باستخدام user.id
    const userResult = await pool.query("SELECT id, name, email, role FROM users WHERE id = $1", [decoded.id]);
    const user = userResult.rows[0];

    if (!user) {
      return res.status(401).json({ message: "المستخدم غير موجود أو غير مصرح." });
    }

    req.user = user; // ✅ اجعل `req.user` يحتوي على كل بيانات المستخدم
    next();
  } catch (err) {
    console.error("خطأ في ميدلوير الحماية:", err);
    return res.status(401).json({ message: "جلسة غير صالحة أو منتهية." });
  }
};


// ✅ ميدلوير لصلاحيات الوصول حسب الدور (مثل admin, user...)
export const authorizeRoles = (...roles: string[]) => {
  return (req: AuthenticatedRequest, res: Response, next: NextFunction) => {
    const userRole = req.user?.role;

    if (!userRole || !roles.includes(userRole)) {
      return res.status(403).json({
        success: false,
        message: "🚫 غير مصرح لك بتنفيذ هذا الإجراء",
      });
    }

    next();
  };
};

