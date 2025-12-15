// src/routes/auth.routes.ts
import { Router } from "express";
import { registerUser, loginUser } from "../controllers/user.controller";
import {
  validateRegister,
  validateLogin,
} from "../middleware/validation.middleware";
import {
  registerLimiter,
  loginLimiter,
} from "../middleware/rateLimit.middleware";

const router = Router();

router.post("/register", registerLimiter, validateRegister, registerUser);
router.post("/login", loginLimiter, validateLogin, loginUser);

export default router;

