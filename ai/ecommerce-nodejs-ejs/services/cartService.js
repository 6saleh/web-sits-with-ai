const Cart = require('../models/Cart');
const Product = require('../models/Product');
const AppError = require('../utils/appError');
const Coupon = require('../models/Coupon');

exports.getUserCart = async (userId) => {
  return await Cart.findOne({ user: userId }).populate('items.product');
};

exports.addToCart = async (userId, productId, quantity = 1) => {
  const product = await Product.findById(productId);
  if (!product) {
    throw new AppError('Product not found', 404);
  }

  if (product.stock < quantity) {
    throw new AppError(`Only ${product.stock} items available in stock`, 400);
  }

  let cart = await Cart.findOne({ user: userId });

  if (!cart) {
    cart = new Cart({ user: userId, items: [] });
  }

  const itemIndex = cart.items.findIndex(item => item.product.toString() === productId);

  if (itemIndex > -1) {
    cart.items[itemIndex].quantity += quantity;
  } else {
    cart.items.push({ product: productId, quantity });
  }

  await cart.save();
  return cart;
};

exports.removeFromCart = async (userId, itemId) => {
  const cart = await Cart.findOne({ user: userId });
  
  if (!cart) {
    throw new AppError('Cart not found', 404);
  }

  cart.items = cart.items.filter(item => item._id.toString() !== itemId);
  await cart.save();
  return cart;
};

exports.updateCartItem = async (userId, itemId, quantity) => {
  if (quantity <= 0) {
    return await this.removeFromCart(userId, itemId);
  }

  const cart = await Cart.findOne({ user: userId });
  
  if (!cart) {
    throw new AppError('Cart not found', 404);
  }

  const itemIndex = cart.items.findIndex(item => item._id.toString() === itemId);

  if (itemIndex === -1) {
    throw new AppError('Item not found in cart', 404);
  }

  const product = await Product.findById(cart.items[itemIndex].product);
  if (product.stock < quantity) {
    throw new AppError(`Only ${product.stock} items available in stock`, 400);
  }

  cart.items[itemIndex].quantity = quantity;
  await cart.save();
  return cart;
};

exports.clearCart = async (userId) => {
  await Cart.findOneAndDelete({ user: userId });
};

exports.applyCoupon = async (userId, couponCode) => {
  const coupon = await Coupon.findOne({ code: couponCode.toUpperCase() });
  if (!coupon || !coupon.isActive || coupon.endDate < new Date()) {
    throw new AppError('Invalid or expired coupon', 400);
  }

  const cart = await Cart.findOne({ user: userId }).populate('items.product');
  if (!cart || cart.items.length === 0) {
    throw new AppError('Cart is empty', 400);
  }

  // Check coupon applicability
  if (coupon.minOrderAmount && cart.totalPrice < coupon.minOrderAmount) {
    throw new AppError(`Minimum order amount of ${coupon.minOrderAmount} required`, 400);
  }

  // Calculate discount
  let discount = 0;
  if (coupon.discountType === 'percentage') {
    discount = cart.totalPrice * (coupon.discountValue / 100);
    if (coupon.maxDiscountAmount && discount > coupon.maxDiscountAmount) {
      discount = coupon.maxDiscountAmount;
    }
  } else {
    discount = coupon.discountValue;
  }

  cart.coupon = coupon._id;
  cart.discount = discount;
  await cart.save();

  return cart;
};