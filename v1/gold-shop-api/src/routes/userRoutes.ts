// src/routes/userRoutes.ts
import express from 'express';
import { Router } from 'express';
import { updateUserProfile, getUserProfile } from '../controllers/userController';
import { authenticate } from '../middlewares/authMiddleware'; // ✅ مهم
import { authenticateToken } from '../middlewares/authMiddleware';
import { authorizeAdmin } from '../middlewares/authorizeAdmin';



const router = Router();

router.get('/admin-only', authenticateToken, authorizeAdmin, (req, res) => {
  return res.json({ message: 'مرحباً أيها المدير! لديك صلاحية الوصول.' });
});

// عرض الملف الشخصي
router.get('/profile', authenticate, getUserProfile);
// تعديل الملف الشخصي
router.put('/profile', authenticate, updateUserProfile);
// مسار محمي: يتطلب توكن صالح
router.get('/profile', authenticateToken, async (req, res) => {
  return res.json({
    message: 'تم التحقق بنجاح',
    user: req.user,
  });
});

export default router;

