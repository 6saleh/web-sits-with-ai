const Cart = require('../models/Cart');
const AppError = require('../utils/appError');

exports.verifyCartOwnership = async (req, res, next) => {
  try {
    const cart = await Cart.findById(req.params.cartId);
    
    if (!cart) {
      return next(new AppError('Cart not found', 404));
    }

    if (cart.user.toString() !== req.user.id) {
      return next(new AppError('You are not authorized to access this cart', 403));
    }

    req.cart = cart;
    next();
  } catch (err) {
    next(err);
  }
};

exports.checkCartNotEmpty = async (req, res, next) => {
  try {
    const cart = await Cart.findOne({ user: req.user.id });
    
    if (!cart || cart.items.length === 0) {
      return next(new AppError('Your cart is empty', 400));
    }

    next();
  } catch (err) {
    next(err);
  }
};