// ملف مؤقت: src/scripts/createAdmin.ts
import { AppDataSource } from '../config/database';
import { User } from '../models/User';
import { UserRole } from '../types/index';
import bcrypt from 'bcryptjs';

const createAdminUser = async () => {
  await AppDataSource.initialize();

  const userRepository = AppDataSource.getRepository(User);

  const existing = await userRepository.findOne({ where: { email: 'admin@admin.com' } });
  if (existing) {
    console.log('📌 المدير موجود مسبقاً');
    return;
  }

  const hashedPassword = await bcrypt.hash('admin123', 10);

  const adminUser = userRepository.create({
    email: 'admin@admin.com',
    password: hashedPassword,
    firstName: 'Super',
    lastName: 'Admin',
    role: UserRole.ADMIN,
  });

  await userRepository.save(adminUser);
  console.log('✅ تم إنشاء حساب المدير بنجاح');
};

createAdminUser();

