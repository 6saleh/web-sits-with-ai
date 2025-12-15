const express = require('express');
const router = express.Router();
const orderController = require('../controllers/orderController');
const { isAuthenticated } = require('../middlewares/authMiddleware');
const { validateRequest } = require('../middlewares/csrfMiddleware');

router.use(isAuthenticated);

router.route('/')
  .get(orderController.getUserOrders);

// router.route('/:id')
//   .get(orderController.getOrderById);

module.exports = router;