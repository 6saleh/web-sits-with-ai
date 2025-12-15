// src/controllers/AuthController.ts
import { Request, Response } from 'express';
import { User } from '../models/User';
import { AppDataSource } from '../config/database';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import { UserRole } from '../types';

export class AuthController {
  // دالة التسجيل
  static async register(req: Request, res: Response) {
    const { email, password, firstName, lastName } = req.body;

    try {
      const userRepo = AppDataSource.getRepository(User);

      const existingUser = await userRepo.findOne({ where: { email } });
      if (existingUser) {
        return res.status(400).json({ message: 'البريد الإلكتروني مستخدم بالفعل' });
      }

      const hashedPassword = await bcrypt.hash(password, 10);

      const newUser = userRepo.create({
        email,
        password: hashedPassword,
        firstName,
        lastName,
        role: UserRole.CUSTOMER // قمنا بتحديد الدور
      });

      await userRepo.save(newUser);

      return res.status(201).json({ message: 'تم إنشاء المستخدم بنجاح' });
    } catch (err) {
      return res.status(500).json({ message: 'حدث خطأ أثناء التسجيل', error: err });
    }
  }

 static async login(req: Request, res: Response) {
    const { email, password } = req.body;

    try {
      const userRepo = AppDataSource.getRepository(User);
      const user = await userRepo.findOne({ where: { email } });

      if (!user) {
        return res.status(400).json({ message: 'البريد الإلكتروني غير موجود' });
      }

      const isPasswordValid = await bcrypt.compare(password, user.password);
      if (!isPasswordValid) {
        console.log("Email:", email);
        console.log("User:", user);
        console.log("Entered password:", password);
        console.log("Hashed password:", user?.password);

        return res.status(401).json({ message: 'كلمة المرور غير صحيحة' });
      }

      // إنشاء التوكن
      const token = jwt.sign(
        { userId: user.id, role: user.role },
        process.env.JWT_SECRET!,
        { expiresIn: '1d' }
      );

      // تحديث وقت تسجيل الدخول
      user.lastLogin = new Date();
      await userRepo.save(user);

      return res.json({ 
        message: 'تم تسجيل الدخول بنجاح',
        token,
        user: {
          id: user.id,
          email: user.email,
          firstName: user.firstName,
          lastName: user.lastName,
          role: user.role
        }
      });
    } catch (err) {
      return res.status(500).json({ message: 'حدث خطأ أثناء تسجيل الدخول', error: err });
    }
  }
}


// دالة إرجاع كل المستخدمين
export const getAllUsers = async (req: Request, res: Response) => {
  try {
    const userRepository = AppDataSource.getRepository(User);
    const users = await userRepository.find();

    res.status(200).json(users);
  } catch (error) {
    console.error('Error fetching users:', error);
    res.status(500).json({ message: 'Server error' });
  }
};
