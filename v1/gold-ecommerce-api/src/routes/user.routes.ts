// src/routes/user.routes.ts
import { Router } from 'express'; // Import Router from Express
import { getUserProfile, updateUserProfile, changeUserPassword } from '../controllers/user.controller'; // Import user controller functions
import { authMiddleware } from '../middleware/auth.middleware'; // Import authentication middleware
import { changePasswordValidationRules, validate } from '../middleware/validation.middleware'; // Import validation middleware and rules

const router = Router(); // Create a new Express Router instance

// All routes defined here will require authentication because authMiddleware is applied first.
router.use(authMiddleware); // Apply authentication middleware to all routes in this router

// GET /api/users/profile
// Route to retrieve the authenticated user's profile. Requires JWT token.
router.get('/profile', getUserProfile);
console.log('Route: GET /api/users/profile registered.');

// PUT /api/users/profile
// Route to update the authenticated user's profile. Requires JWT token.
router.put('/profile', updateUserProfile); // No specific body validation for profile update for now, can be added later
console.log('Route: PUT /api/users/profile registered.');

// PUT /api/users/change-password
// Route to change the authenticated user's password. Requires JWT token and specific validation.
router.put('/change-password', changePasswordValidationRules, validate, changeUserPassword);
console.log('Route: PUT /api/users/change-password registered.');

export default router; // Export the configured router
