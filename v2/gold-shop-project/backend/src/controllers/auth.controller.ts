// src/controllers/auth.controller.ts

import { Request, Response } from 'express';
import { validate } from 'class-validator';
import * as bcrypt from 'bcryptjs'; // استيراد مكتبة التشفير
import * as jwt from 'jsonwebtoken'; // استيراد مكتبة JWT
import { SignOptions } from 'jsonwebtoken'; // استيراد نوع SignOptions لتوضيح الخيارات
import { AppDataSource } from '../config/data-source';
import { User } from '../entities/User';
import { JWT_SECRET, JWT_EXPIRES_IN } from '../config/constants'; // استيراد الثوابت

// Register a new user
export const register = async (req: Request, res: Response) => {
    const { email, password, firstName, lastName, phone, address } = req.body;

    // 1. إنشاء كائن مستخدم جديد للتحقق من الصحة
    const user = new User();
    user.email = email;
    user.password = password; // هنا ستكون كلمة المرور نص عادي، لكننا سنقوم بتشفيرها لاحقًا
    user.firstName = firstName;
    user.lastName = lastName;
    user.phone = phone;
    user.address = address; // تأكد أن `address` يطابق بنية فئة `Address`

    // 2. التحقق من صحة البيانات باستخدام class-validator
    const errors = await validate(user, { validationError: { target: false } });
    if (errors.length > 0) {
        // إذا كانت هناك أخطاء في التحقق من الصحة، أرسل 400 Bad Request
        console.error('Validation errors:', errors);
        return res.status(400).json(errors.map(err => Object.values(err.constraints || {})).flat());
    }

    // 3. التحقق مما إذا كان المستخدم موجودًا بالفعل
    const userRepository = AppDataSource.getRepository(User);
    try {
        const existingUser = await userRepository.findOne({ where: { email } });
        if (existingUser) {
            return res.status(409).json({ message: 'User with this email already exists' }); // 409 Conflict
        }

        // 4. تشفير كلمة المرور قبل حفظها
        const hashedPassword = await bcrypt.hash(password, 10); // 10 هو عامل صعوبة التشفير (salt rounds)
        user.password = hashedPassword;

        // 5. حفظ المستخدم الجديد في قاعدة البيانات
        await userRepository.save(user);

        // 6. توليد JSON Web Token (JWT)
        const tokenOptions: SignOptions = {
            expiresIn: JWT_EXPIRES_IN as any,
        };
        const token = jwt.sign(
            { userId: user.id, role: user.role }, // Payload
            JWT_SECRET as string, // السر
            tokenOptions // ✅ تمرير كائن الخيارات المصرح بنوعه
        );

        // 7. إرسال الاستجابة (التوكن ومعلومات المستخدم)
        res.status(201).json({
            message: 'User registered successfully',
            token,
            user: {
                id: user.id,
                email: user.email,
                firstName: user.firstName,
                lastName: user.lastName,
                role: user.role,
                isVerified: user.isVerified,
            },
        });

    } catch (error) {
        console.error('Error during registration:', error);
        res.status(500).json({ message: 'Server error during registration' }); // 500 Internal Server Error
    }
};

// Login an existing user
export const login = async (req: Request, res: Response) => {
    const { email, password } = req.body;

    // 1. التحقق الأساسي من توفر البيانات
    if (!email || !password) {
        return res.status(400).json({ message: 'Email and password are required' });
    }

    const userRepository = AppDataSource.getRepository(User);
    try {
        // 2. البحث عن المستخدم بالبريد الإلكتروني
        const user = await userRepository.findOne({ where: { email } });
        if (!user) {
            return res.status(401).json({ message: 'Invalid credentials' }); // 401 Unauthorized
        }

        // 3. مقارنة كلمة المرور المدخلة بكلمة المرور المشفرة
        const isMatch = await bcrypt.compare(password, user.password);
        if (!isMatch) {
            return res.status(401).json({ message: 'Invalid credentials' });
        }

        // 4. تحديث تاريخ آخر تسجيل دخول
        user.lastLogin = new Date();
        await userRepository.save(user); // حفظ التغيير

         // 5. توليد JSON Web Token (JWT)
        const tokenOptions: SignOptions = {
            expiresIn: JWT_EXPIRES_IN as any,
        };
        const token = jwt.sign(
            { userId: user.id, role: user.role },
            JWT_SECRET as string,
            tokenOptions // ✅ تمرير كائن الخيارات المصرح بنوعه
        );

        // 6. إرسال الاستجابة
        res.status(200).json({
            message: 'Logged in successfully',
            token,
            user: {
                id: user.id,
                email: user.email,
                firstName: user.firstName,
                lastName: user.lastName,
                role: user.role,
                isVerified: user.isVerified,
            },
        });

    } catch (error) {
        console.error('Error during login:', error);
        res.status(500).json({ message: 'Server error during login' });
    }
};
