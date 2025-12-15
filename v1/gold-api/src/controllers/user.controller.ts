import { Request, Response } from "express";
import bcrypt from "bcrypt";
import jwt, { SignOptions, Secret } from 'jsonwebtoken';
import { pool } from "../config/database";
import { AuthenticatedRequest } from "../middleware/auth.middleware";
import  logger  from "../utils/logger"
import { JwtPayload } from "../tyeps/user.types";


// تسجيل مستخدم جديد
export const registerUser = async (req: Request, res: Response) => {
  try {
    const { name, email, password } = req.body;

    if (!name || !email || !password) {
      return res.status(400).json({ message: "جميع الحقول مطلوبة" });
    }

    const existingUser = await pool.query("SELECT * FROM users WHERE email = $1", [email]);
    if (existingUser.rows.length > 0) {
      return res.status(409).json({ message: "البريد الإلكتروني مستخدم بالفعل" });
    }

    const hashedPassword = await bcrypt.hash(password, 12);

    const result = await pool.query(
      "INSERT INTO users (name, email, password) VALUES ($1, $2, $3) RETURNING id, name, email",
      [name, email, hashedPassword]
    );

    return res.status(201).json({
      message: "تم إنشاء المستخدم بنجاح",
      user: result.rows[0],
    });

  } catch (err) {
    console.error("❌ خطأ أثناء التسجيل:", err);
    return res.status(500).json({ message: "حدث خطأ أثناء التسجيل" });
  }
};

// تسجيل الدخول
export const loginUser = async (req: Request, res: Response) => {
  try {
    const { email, password } = req.body;

    if (!email || !password) {
      return res.status(400).json({ message: "البريد وكلمة المرور مطلوبان" });
    }

    const userResult = await pool.query("SELECT * FROM users WHERE email = $1", [email]);
    const user = userResult.rows[0];

    if (!user) {
      return res.status(401).json({ message: "بيانات تسجيل الدخول غير صحيحة" });
    }

    const isPasswordValid = await bcrypt.compare(password, user.password);
    if (!isPasswordValid) {
      return res.status(401).json({ message: "كلمة المرور غير صحيحة" });
    }

    // إنشاء التوكن
    const payload = { id: user.id };
    const secret = process.env.JWT_SECRET as Secret;
    const options: SignOptions = {
      expiresIn: process.env.JWT_EXPIRES_IN as SignOptions['expiresIn'] || '7d',
    };

    if (!secret) {
      throw new Error("JWT_SECRET is missing in .env");
    }

    const token = jwt.sign(payload, secret, options);

    return res.status(200).json({
      message: "تم تسجيل الدخول بنجاح",
      token,
      user: {
        id: user.id,
        name: user.name,
        email: user.email,
        role: user.role, // ✅ تمت إضافته هنا
      },
    });

  } catch (err) {
    console.error("❌ خطأ أثناء تسجيل الدخول:", err);
    return res.status(500).json({ message: "حدث خطأ أثناء تسجيل الدخول" });
  }
};

// الحصول على الملف الشخصي
export const getProfile = async (req: AuthenticatedRequest, res: Response) => {
  try {
    // تحويل userId إلى رقم صريح
    const userId = Number(req.user?.id);

    const result = await pool.query("SELECT id, name, email FROM users WHERE id = $1", [userId]);
    const user = result.rows[0];

    return res.status(200).json({ user });
  } catch (err) {
    console.error("❌ خطأ أثناء جلب البيانات:", err);
    return res.status(500).json({ message: "حدث خطأ أثناء جلب البيانات" });
  }
};

export const updateProfile = async (req: Request, res: Response) => {
  try {
    const { name, email } = req.body;
    // تحويل userId إلى رقم صريح
    const userId = Number((req as any).user.userId);

    if (!name && !email) {
      return res.status(400).json({ message: "الاسم أو البريد مطلوب" });
    }

    // تحديث القيم التي تم إرسالها فقط
    const fieldsToUpdate = [];
    const values: any[] = [];
    let index = 1;

    if (name) {
      fieldsToUpdate.push(`name = $${index++}`);
      values.push(name);
    }

    if (email) {
      fieldsToUpdate.push(`email = $${index++}`);
      values.push(email);
    }

    values.push(userId); // آخر قيمة هي الـ userId للشرط WHERE

    const query = `
      UPDATE users
      SET ${fieldsToUpdate.join(', ')}
      WHERE id = $${index}
      RETURNING id, name, email
    `;

    const result = await pool.query(query, values);

    return res.status(200).json({
      message: "تم تحديث الملف الشخصي بنجاح",
      user: result.rows[0],
    });
  } catch (err) {
    console.error("❌ خطأ في تحديث الملف الشخصي:", err);
    return res.status(500).json({ message: "حدث خطأ أثناء تحديث الملف الشخصي" });
  }
};

// تغيير كلمة المرور
export const changePassword = async (req: Request, res: Response) => {
  const { currentPassword, newPassword } = req.body;
  // تحويل userId إلى رقم صريح
  const userId = Number((req as any).user.userId);

  if (!currentPassword || !newPassword) {
    return res.status(400).json({ message: 'كلمة المرور الحالية والجديدة مطلوبة' });
  }

  // تحقق من شروط كلمة المرور الجديدة
  if (newPassword.length < 8 || !/[A-Z]/.test(newPassword)) {
    return res.status(400).json({
      message: 'كلمة المرور الجديدة يجب أن تكون أطول من 8 أحرف وتحتوي على حرف كبير واحد على الأقل',
    });
  }

  try {
    const result = await pool.query('SELECT password FROM users WHERE id = $1', [userId]);

    if (result.rows.length === 0) {
      return res.status(404).json({ message: 'المستخدم غير موجود' });
    }

    const user = result.rows[0];

    const isMatch = await bcrypt.compare(currentPassword, user.password);
    if (!isMatch) {
      return res.status(401).json({ message: 'كلمة المرور الحالية غير صحيحة' });
    }

    const hashedPassword = await bcrypt.hash(newPassword, 12);
    await pool.query('UPDATE users SET password = $1 WHERE id = $2', [hashedPassword, userId]);

    res.status(200).json({ message: 'تم تغيير كلمة المرور بنجاح' });
  } catch (err) {
    console.error('خطأ في تغيير كلمة المرور:', err);
    res.status(500).json({ message: 'حدث خطأ أثناء تغيير كلمة المرور' });
  }
};


// ✅ Get all users (admin only)
export const getAllUsers = async (req: Request, res: Response) => {
  try {
    const result = await pool.query("SELECT id, name, email, role, created_at FROM users ORDER BY created_at DESC");

    res.status(200).json({
      success: true,
      message: "تم جلب المستخدمين بنجاح",
      data: result.rows,
    });

    logger.info("جلب جميع المستخدمين بواسطة مسؤول.");
  } catch (error) {
    logger.error("فشل في جلب المستخدمين:", error);
    res.status(500).json({
      success: false,
      message: "حدث خطأ أثناء جلب المستخدمين",
    });
  }
};
