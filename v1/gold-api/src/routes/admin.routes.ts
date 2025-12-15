// src/routes/admin.routes.ts
import { Router } from "express";
import {
  getAdminDashboard,
  getAllUsers,
  deleteUser,
  updateUserRole,
  getDashboardStats,
} from "../controllers/admin.controller";
import { protect, authorizeRoles } from "../middleware/auth.middleware";

const router = Router();
// 🛡️ تأكد من أن المستخدم مسجل دخول وأدمن
router.use(protect);
router.use(authorizeRoles("admin"));

// 📊 إحصائيات لوحة التحكم
router.get("/dashboard", getDashboardStats);

// ✅ لوحة تحكم الأدمن - الإحصائيات
router.get("/dashboard", protect, authorizeRoles("admin"), getAdminDashboard);
// ✅ جلب كل المستخدمين
router.get("/users", protect, authorizeRoles("admin"), getAllUsers);
// ✅ حذف مستخدم
router.delete("/users/:id", protect, authorizeRoles("admin"), deleteUser);
// ✅ تحديث صلاحية المستخدم
router.patch("/users/:id/role", protect, authorizeRoles("admin"), updateUserRole);


export default router;

