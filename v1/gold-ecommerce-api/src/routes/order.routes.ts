// src/routes/order.routes.ts
import { Router } from 'express'; // Import Router from Express
import { createOrder, getUserOrders } from '../controllers/order.controller'; // Import order controller functions
import { authMiddleware } from '../middleware/auth.middleware'; // Import authentication middleware
import { createOrderValidationRules, validate } from '../middleware/validation.middleware'; // Import validation middleware and rules

const router = Router(); // Create a new Express Router instance

// Apply authentication middleware to all routes in this router.
router.use(authMiddleware);

// POST /api/orders
// Route to create a new order. Requires JWT token and specific validation.
router.post('/', createOrderValidationRules, validate, createOrder);
console.log('Route: POST /api/orders registered.');

// GET /api/orders
// Route to retrieve orders for the authenticated user. Requires JWT token.
router.get('/', getUserOrders);
console.log('Route: GET /api/orders registered.');

export default router; // Export the configured router
