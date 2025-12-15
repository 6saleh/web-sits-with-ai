const Order = require('../models/Order');
const Product = require('../models/Product');
const Cart = require('../models/Cart');
const AppError = require('../utils/appError');
const emailService = require('./emailService');

exports.createOrder = async (userId, shippingAddress, paymentMethod) => {
  // 1) Get cart and check if it exists and not empty
  const cart = await Cart.findOne({ user: userId }).populate('items.product');
  if (!cart || cart.items.length === 0) {
    throw new AppError('Your cart is empty', 400);
  }

  // 2) Check product availability
  for (const item of cart.items) {
    const product = await Product.findById(item.product._id);
    if (product.stock < item.quantity) {
      throw new AppError(`Product ${product.name} is out of stock`, 400);
    }
  }

  // 3) Calculate total price
  const items = cart.items.map(item => ({
    product: item.product._id,
    quantity: item.quantity,
    price: item.product.price
  }));

  // 4) Create order
  const order = await Order.create({
    user: userId,
    items,
    shippingAddress,
    paymentMethod,
    totalPrice: cart.totalPrice - (cart.discount || 0),
    discount: cart.discount || 0,
    coupon: cart.coupon
  });

  // 5) Update product stock
  for (const item of cart.items) {
    await Product.findByIdAndUpdate(item.product._id, {
      $inc: { stock: -item.quantity, sold: item.quantity }
    });
  }

  // 6) Clear cart
  await Cart.findByIdAndDelete(cart._id);

  // 7) Send confirmation email
  const user = await User.findById(userId);
  await emailService.sendOrderConfirmation(user, order);

  return order;
};

exports.getUserOrders = async (userId, page = 1, limit = 10) => {
  const skip = (page - 1) * limit;

  const orders = await Order.find({ user: userId })
    .sort('-createdAt')
    .skip(skip)
    .limit(limit)
    .populate('items.product');

  const count = await Order.countDocuments({ user: userId });

  return {
    orders,
    total: count,
    pages: Math.ceil(count / limit),
    currentPage: page
  };
};

exports.getOrderById = async (orderId, userId) => {
  const order = await Order.findById(orderId)
    .populate('user')
    .populate('items.product')
    .populate('shippingAddress');

  if (!order) {
    throw new AppError('Order not found', 404);
  }

  if (order.user._id.toString() !== userId.toString()) {
    throw new AppError('You are not authorized to view this order', 403);
  }

  return order;
};

exports.updateOrderStatus = async (orderId, status) => {
  const allowedStatuses = ['processing', 'shipped', 'delivered', 'cancelled'];
  if (!allowedStatuses.includes(status)) {
    throw new AppError('Invalid order status', 400);
  }

  const order = await Order.findByIdAndUpdate(
    orderId,
    { orderStatus: status },
    { new: true, runValidators: true }
  );

  if (!order) {
    throw new AppError('Order not found', 404);
  }

  // If order is cancelled, return stock to products
  if (status === 'cancelled') {
    for (const item of order.items) {
      await Product.findByIdAndUpdate(item.product, {
        $inc: { stock: item.quantity, sold: -item.quantity }
      });
    }
  }

  return order;
};