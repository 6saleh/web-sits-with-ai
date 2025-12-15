// src/routes/auth.routes.ts

import { Router } from 'express';
import { register, login } from '../controllers/auth.controller';

const router = Router();

// تعريف مسار التسجيل (POST /api/auth/register)
router.post('/register', register);

// تعريف مسار تسجيل الدخول (POST /api/auth/login)
router.post('/login', login);

export default router;
