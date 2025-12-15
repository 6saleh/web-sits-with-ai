// src/routes/auth.routes.ts
import { Router } from 'express'; // Import Router from Express
import { register, login } from '../controllers/user.controller'; // Import register and login functions from user controller
import { registerValidationRules, loginValidationRules, validate } from '../middleware/validation.middleware'; // Import validation middleware and rules
import { rateLimit } from 'express-rate-limit'; // Import rateLimit specifically for auth routes

const router = Router(); // Create a new Express Router instance

/**
 * @description Specific rate limiter for authentication routes.
 * Auth routes are often targeted by brute-force attacks, so they need stricter limits.
 * @security Prevents brute-force login/registration attempts.
 */
const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 10, // Limit each IP to 10 requests per window for auth (stricter than general API limit)
  message: 'Too many authentication attempts from this IP, please try again after 15 minutes.',
  standardHeaders: true,
  legacyHeaders: false,
});


// POST /api/auth/register
// Route for user registration.
// Applies authLimiter first, then validation rules, then the validation check, then the controller function.
router.post('/register', authLimiter, registerValidationRules, validate, register);
console.log('Route: POST /api/auth/register registered.');

// POST /api/auth/login
// Route for user login.
// Applies authLimiter first, then validation rules, then the validation check, then the controller function.
router.post('/login', authLimiter, loginValidationRules, validate, login);
console.log('Route: POST /api/auth/login registered.');

export default router; // Export the configured router
