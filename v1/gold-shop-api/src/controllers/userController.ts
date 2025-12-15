import { Request, Response } from 'express';
import { AppDataSource } from '../config/database';
import { User } from '../models/User';

// عرض الملف الشخصي الحالي
export const getUserProfile = async (req: Request, res: Response) => {
  const userRepository = AppDataSource.getRepository(User);
  const user = await userRepository.findOneBy({ id: req.user!.id });

  if (!user) {
    return res.status(404).json({ message: 'المستخدم غير موجود' });
  }

  // لا ترجع كلمة المرور
  const { password, ...userWithoutPassword } = user;
  res.json(userWithoutPassword);
};

// تحديث الملف الشخصي
export const updateUserProfile = async (req: Request, res: Response) => {
  const userRepository = AppDataSource.getRepository(User);
  const user = await userRepository.findOneBy({ id: req.user!.id });

  if (!user) {
    return res.status(404).json({ message: 'المستخدم غير موجود' });
  }

  const { firstName, lastName, phone, address } = req.body;

  // تحديث الحقول
  user.firstName = firstName || user.firstName;
  user.lastName = lastName || user.lastName;
  user.phone = phone || user.phone;
  user.address = address || user.address;

  await userRepository.save(user);

  // لا ترجع كلمة المرور
  const { password, ...userWithoutPassword } = user;
  res.json({ message: 'تم تحديث الملف الشخصي بنجاح', user: userWithoutPassword });
};

