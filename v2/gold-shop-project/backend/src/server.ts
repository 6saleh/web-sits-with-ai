// src/server.ts

import 'reflect-metadata';
import express from 'express';
import dotenv from 'dotenv';
import { AppDataSource } from './config/data-source';
import authRoutes from './routes/auth.routes'; // ✅ استيراد مسارات المصادقة
import cors from 'cors'; // ✅ استيراد CORS

// تحميل متغيرات البيئة من ملف .env
dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;

// ✅ إضافة CORS middleware
// هذا يسمح لـ Frontend (الذي قد يعمل على منفذ أو نطاق مختلف) بالاتصال بالـ Backend.
// في بيئة الإنتاج، يجب عليك تقييد origin للسماح فقط لنطاق موقعك:
// app.use(cors({ origin: 'http://your-frontend-domain.com' }));
app.use(cors()); // في بيئة التطوير، هذا يسمح بالوصول من أي مكان

// Middleware أساسي لتحليل JSON bodies في الطلبات
app.use(express.json());

// نقطة نهاية تجريبية بسيطة (يمكنك إبقاءها أو حذفها لاحقًا)
app.get('/', (req, res) => {
    res.send('مرحبًا بك في واجهة برمجة تطبيقات متجر الذهب!');
});

// ✅ استخدام مسارات المصادقة
// جميع المسارات في auth.routes.ts ستكون مسبوقة بـ '/api/auth'
app.use('/api/auth', authRoutes);

// توصيل قاعدة البيانات وبدء تشغيل الخادم
AppDataSource.initialize()
    .then(() => {
        console.log('تم الاتصال بقاعدة البيانات بنجاح!');
        app.listen(PORT, () => {
            console.log(`خادم الـ Backend يعمل على المنفذ ${PORT}`);
            console.log(`يمكنك زيارة: http://localhost:${PORT}`);
        });
    })
    .catch((error) => console.error('خطأ في الاتصال بقاعدة البيانات:', error));
