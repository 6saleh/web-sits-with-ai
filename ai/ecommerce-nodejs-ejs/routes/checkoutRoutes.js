const express = require('express');
const router = express.Router();
const checkoutController = require('../controllers/checkoutController');
const { isAuthenticated } = require('../middlewares/authMiddleware');
const { validateRequest } = require('../middlewares/csrfMiddleware');

router.use(isAuthenticated);

router.get('/', checkoutController.getCheckout);
router.post('/payment-intent', validateRequest, checkoutController.createPaymentIntent);
router.post('/process', validateRequest, checkoutController.processCheckout);

module.exports = router;