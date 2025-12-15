// scripts/generateAdminToken.ts

import jwt from "jsonwebtoken";
import dotenv from "dotenv";

dotenv.config();

const secret = process.env.JWT_SECRET;

if (!secret) {
  console.error("❌ لم يتم العثور على JWT_SECRET في ملف .env");
  process.exit(1);
}

// 👇 معلومات المستخدم الإداري
const payload = {
  userId: 1,                         // ← عدله حسب ID الموجود في قاعدة البيانات
  email: "admin@example.com",        // ← الإيميل الفعلي للمستخدم
  role: "admin",                     // ← الدور الإداري مهم جداً
};

const token = jwt.sign(payload, secret, { expiresIn: "7d" });

console.log("🔐 Generated Admin Token:");
console.log(token);

