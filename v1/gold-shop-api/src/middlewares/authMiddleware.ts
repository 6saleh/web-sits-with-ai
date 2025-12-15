import { Request, Response, NextFunction } from 'express';
import { AppDataSource } from '../config/database';
import { User } from '../models/User';
import jwt from 'jsonwebtoken';



export const authenticate = async (req: Request, res: Response, next: NextFunction) => {
  const authHeader = req.headers.authorization;

  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return res.status(401).json({ message: 'غير مصرح - لا يوجد توكن' });
  }

  const token = authHeader.split(' ')[1];

  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET!) as JwtPayload;
    
    // التحقق من وجود المستخدم في قاعدة البيانات (اختياري)
    const userRepository = AppDataSource.getRepository(User);
    const user = await userRepository.findOneBy({ id: decoded.userId });
    
    if (!user) {
      return res.status(401).json({ message: 'المستخدم غير موجود' });
    }

    // تعيين بيانات التوكن فقط (أو يمكن تعيين user كاملاً إذا عدلت النوع)
    req.user = decoded;
    
    next();
  } catch (error) {
    console.error('فشل التحقق من التوكن:', error);
    
    if (error instanceof jwt.TokenExpiredError) {
      return res.status(401).json({ message: 'انتهت صلاحية التوكن' });
    }
    
    return res.status(401).json({ message: 'توكن غير صالح' });
  }
};
