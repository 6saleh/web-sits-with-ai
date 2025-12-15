const express = require('express');
const router = express.Router();
const paymentController = require('../controllers/paymentController');
const { isAuthenticated } = require('../middlewares/authMiddleware');
const { validateRequest } = require('../middlewares/csrfMiddleware');

router.use(isAuthenticated);

router.post('/stripe', validateRequest, paymentController.processStripePayment);
router.post('/paypal', validateRequest, paymentController.processPaypalPayment);
router.post('/cod', validateRequest, paymentController.processCashOnDelivery);

// Webhook handler (no CSRF protection needed for webhooks)
router.post('/stripe-webhook', 
  express.raw({ type: 'application/json' }), 
  paymentController.handleStripeWebhook
);

module.exports = router;