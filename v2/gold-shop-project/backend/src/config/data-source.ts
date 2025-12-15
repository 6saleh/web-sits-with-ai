// src/config/data-source.ts

import 'reflect-metadata'; // هذا السطر ضروري هنا أيضًا لـ TypeORM
import { DataSource } from 'typeorm';
import dotenv from 'dotenv';
import { User } from '../entities/User';

dotenv.config(); // تأكد من تحميل متغيرات البيئة هنا أيضًا

// AppDataSource هو كائن DataSource الخاص بـ TypeORM الذي سيتولى الاتصال بقاعدة البيانات
export const AppDataSource = new DataSource({
    type: 'postgres', // نوع قاعدة البيانات التي نستخدمها
    host: process.env.DB_HOST || 'db', // عنوان مضيف قاعدة البيانات (استخدم 'db' لأنه اسم خدمة Docker Compose)
    port: parseInt(process.env.DB_PORT || '5432', 10), // منفذ قاعدة البيانات (تحويل إلى رقم)
    username: process.env.DB_USER || 'golduser', // اسم المستخدم لقاعدة البيانات
    password: process.env.DB_PASSWORD || 'goldpassword', // كلمة المرور لقاعدة البيانات
    database: process.env.DB_NAME || 'gold_shop_db', // اسم قاعدة البيانات
    synchronize: true, // مهم: هذه الخاصية تستخدم للمزامنة التلقائية للجداول.
                        // في بيئة التطوير، يمكنك تعيينها إلى 'true' لجعل TypeORM ينشئ الجداول تلقائيًا بناءً على Entities الخاصة بك.
                        // في بيئة الإنتاج، يجب أن تكون 'false' ويجب استخدام الهجرات (Migrations) لإدارة تغييرات الجداول.
    logging: false, // تعيين إلى 'true' لعرض استعلامات SQL المنفذة في الـ console (مفيد للتصحيح)
    entities: [User], // مصفوفة لتحديد مسارات ملفات الـ Entities (الجداول) الخاصة بك. سنضيفها لاحقًا.
    migrations: [], // مصفوفة لتحديد مسارات ملفات الهجرات (سنستخدمها لاحقًا في الإنتاج)
    subscribers: [], // لمتابعة الأحداث في قاعدة البيانات (متقدم)
});
