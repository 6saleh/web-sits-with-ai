import 'reflect-metadata';
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import dotenv from 'dotenv';
import { AppDataSource } from './config/database';
import { UserService } from './services/UserService';
import { UserRole } from './types/index'
import authRoutes from './routes/authRoutes';
import testRoutes from './routes/testRoutes';
import userRoutes from './routes/userRoutes';

// تحميل متغيرات البيئة
dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;

// إعداد الوسطاء الأساسية
app.use(helmet()); // أمان الهيدرز
app.use(cors({
  origin: process.env.FRONTEND_URL || 'http://localhost:3000',
  credentials: true
}));
app.use(express.json()); // هذه السطر مهم جدًا
app.use(express.json({ limit: '11mb' })); // قراءة JSON من الطلبات
app.use(express.urlencoded({ extended: true })); // قراءة form data
app.use('/api/auth', authRoutes);
app.use('/api/test', testRoutes);
app.use('/api/users', userRoutes);



// مسار تجريبي للتأكد من عمل الخادم
app.get('/health', (req, res) => {
  res.json({ 
    status: 'OK', 
    message: 'Gold Shop API is running!',
    timestamp: new Date().toISOString()
  });
});

// بدء تشغيل الخادم
async function startServer() {
  try {
    // الاتصال بقاعدة البيانات
    await AppDataSource.initialize();
    console.log('✅ Database connected successfully');
    
    // تشغيل الخادم
    app.listen(PORT, () => {
      console.log(`🚀 Server is running on port ${PORT}`);
      console.log(`📍 Health check: http://localhost:${PORT}/health`);
    });
    
  } catch (error) {
    console.error('❌ Error starting server:', error);
    process.exit(1);
  }
}

startServer();
