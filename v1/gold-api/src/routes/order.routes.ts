// src/routes/order.routes.ts

import express from "express";
import { getAllOrders, getMyOrders, createOrder } from "../controllers/order.controller";
import { protect } from "../middleware/auth.middleware";
import { authorizeRoles, getTokenFromHeader } from "../middleware/auth.middleware";

const router = express.Router();

// فقط الأدمن يمكنه عرض كل الطلبات
router.get("/", protect, authorizeRoles("admin"), getAllOrders);
router.get("/my", protect, getTokenFromHeader, getMyOrders); // لا حاجة لصلاحية admin، فقط تسجيل دخول
router.post("/", protect, getTokenFromHeader, createOrder); // ⬅️ هذا الجديد
router.post("/orders", protect, getTokenFromHeader, createOrder); // ⬅️ هذا الجديد


export default router;

