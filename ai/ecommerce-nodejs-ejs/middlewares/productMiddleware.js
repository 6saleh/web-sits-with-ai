const Product = require('../models/Product');
const AppError = require('../utils/appError');

exports.checkProductOwnership = async (req, res, next) => {
  try {
    const product = await Product.findById(req.params.productId);
    
    if (!product) {
      return next(new AppError('Product not found', 404));
    }

    if (product.seller.toString() !== req.user.id && req.user.role !== 'admin') {
      return next(new AppError('You are not authorized to modify this product', 403));
    }

    req.product = product;
    next();
  } catch (err) {
    next(err);
  }
};

exports.checkProductStock = async (req, res, next) => {
  try {
    const product = await Product.findById(req.params.productId);
    
    if (!product) {
      return next(new AppError('Product not found', 404));
    }

    if (product.stock < req.body.quantity) {
      return next(new AppError(`Only ${product.stock} items available in stock`, 400));
    }

    req.product = product;
    next();
  } catch (err) {
    next(err);
  }
};