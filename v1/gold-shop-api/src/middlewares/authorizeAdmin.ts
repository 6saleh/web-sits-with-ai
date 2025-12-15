import { Request, Response, NextFunction } from 'express';
import jwt from 'jsonwebtoken';

interface JwtPayload {
  userId: string;
  role: string;
}

export function authorizeAdmin(req: Request, res: Response, next: NextFunction) {
  const authHeader = req.headers.authorization;

  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return res.status(401).json({ message: 'لم يتم توفير رمز التوكن' });
  }

  const token = authHeader.split(' ')[1];

  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET!) as JwtPayload;

    if (decoded.role !== 'admin') {
      return res.status(403).json({ message: 'غير مصرح لك، صلاحيات المدير فقط' });
    }

    // التوكن صحيح وهو مدير
    next();
  } catch (err) {
    return res.status(401).json({ message: 'رمز التوكن غير صالح أو منتهي الصلاحية' });
  }
}

