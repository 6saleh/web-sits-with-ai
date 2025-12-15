import 'reflect-metadata';
import bcrypt from 'bcryptjs';
import { AppDataSource } from './src/config/database';
import { User } from './src/models/User';

async function checkPasswords() {
  try {
    await AppDataSource.initialize();
    const userRepo = AppDataSource.getRepository(User);
    const users = await userRepo.find();

    console.log(`🔍 فحص ${users.length} مستخدم(ين):\n`);

    for (const user of users) {
      const isHashed = user.password.startsWith('$2b$') || user.password.startsWith('$2a$');
      if (isHashed) {
        console.log(`✅ [${user.email}] كلمة المرور مشفّرة`);
      } else {
        console.log(`❌ [${user.email}] كلمة المرور غير مشفّرة: ${user.password}`);
      }
    }

    await AppDataSource.destroy();
  } catch (err) {
    console.error('❌ خطأ أثناء الفحص:', err);
  }
}

checkPasswords();

