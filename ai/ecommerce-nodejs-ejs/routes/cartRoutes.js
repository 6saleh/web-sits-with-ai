const express = require('express');
const router = express.Router();
const cartController = require('../controllers/cartController');
const { validateRequest } = require('../middlewares/csrfMiddleware');
const { isAuthenticated } = require('../middlewares/authMiddleware');

router.use(isAuthenticated);

router.route('/')
  .get(cartController.getCart)
  .post(validateRequest, cartController.addToCart)
  .delete(validateRequest, cartController.clearCart);

// router.post('/apply-coupon', validateRequest, cartController.applyCoupon);

router.route('/:itemId')
  .patch(validateRequest, cartController.updateCartItem)
  .delete(validateRequest, cartController.removeFromCart);

module.exports = router;