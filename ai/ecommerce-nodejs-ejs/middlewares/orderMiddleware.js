const Order = require('../models/Order');
const AppError = require('../utils/appError');

exports.verifyOrderOwnership = async (req, res, next) => {
  try {
    const order = await Order.findById(req.params.orderId);
    
    if (!order) {
      return next(new AppError('Order not found', 404));
    }

    if (order.user.toString() !== req.user.id && req.user.role !== 'admin') {
      return next(new AppError('You are not authorized to access this order', 403));
    }

    req.order = order;
    next();
  } catch (err) {
    next(err);
  }
};

exports.checkOrderStatus = (allowedStatuses) => {
  return async (req, res, next) => {
    try {
      const order = await Order.findById(req.params.orderId);
      
      if (!allowedStatuses.includes(order.orderStatus)) {
        return next(new AppError(`Order must be in one of these statuses: ${allowedStatuses.join(', ')}`, 400));
      }

      next();
    } catch (err) {
      next(err);
    }
  };
};