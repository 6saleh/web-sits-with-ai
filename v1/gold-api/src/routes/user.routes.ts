// src/routes/user.routes.ts
import { Router } from "express";
import {
  getProfile,
  updateProfile,
  changePassword,
} from "../controllers/user.controller";
import {
  protect
} from "../middleware/auth.middleware";
import { validateProfileUpdate } from "../middleware/validation.middleware";

const router = Router();

// 🛡️ مسارات محمية للمستخدمين
router.get("/profile", protect, getProfile);
router.put("/profile", protect, validateProfileUpdate, updateProfile);
router.put("/change-password", protect, changePassword);

export default router;

