const Cart = require('../models/Cart');
const Order = require('../models/Order');
const Address = require('../models/Address');
const AppError = require('../utils/appError');
const catchAsync = require('../utils/catchAsync');
const stripe = require('stripe')(process.env.STRIPE_SECRET_KEY);

exports.getCheckout = catchAsync(async (req, res, next) => {
  // 1) Get the cart and verify it's not empty
  const cart = await Cart.findOne({ user: req.user.id }).populate('items.product');
  if (!cart || cart.items.length === 0) {
    return next(new AppError('Your cart is empty', 400));
  }

  // 2) Get user addresses
  const addresses = await Address.find({ user: req.user.id });

  // 3) Render checkout page
  res.status(200).render('checkout/shipping', {
    title: 'Checkout',
    cart,
    addresses
  });
});

exports.createPaymentIntent = catchAsync(async (req, res, next) => {
  // 1) Get cart and verify
  const cart = await Cart.findOne({ user: req.user.id });
  if (!cart || cart.items.length === 0) {
    return next(new AppError('Your cart is empty', 400));
  }

  // 2) Create payment intent
  const paymentIntent = await stripe.paymentIntents.create({
    amount: cart.totalPrice * 100,
    currency: 'usd',
    metadata: { userId: req.user.id.toString() }
  });

  res.status(200).json({
    status: 'success',
    clientSecret: paymentIntent.client_secret
  });
});

exports.processCheckout = catchAsync(async (req, res, next) => {
  const { shippingAddress, paymentMethod } = req.body;

  // 1) Verify shipping address exists
  const address = await Address.findOne({
    _id: shippingAddress,
    user: req.user.id
  });
  if (!address) {
    return next(new AppError('Shipping address not found', 404));
  }

  // 2) Get cart and verify it's not empty
  const cart = await Cart.findOne({ user: req.user.id }).populate('items.product');
  if (!cart || cart.items.length === 0) {
    return next(new AppError('Your cart is empty', 400));
  }

  // 3) Verify product availability
  for (const item of cart.items) {
    const product = await Product.findById(item.product._id);
    if (product.stock < item.quantity) {
      return next(new AppError(`Product ${product.name} is out of stock`, 400));
    }
  }

  // 4) Create order
  const order = new Order({
    user: req.user.id,
    items: cart.items.map(item => ({
      product: item.product._id,
      quantity: item.quantity,
      price: item.product.price
    })),
    shippingAddress: address._id,
    paymentMethod,
    totalPrice: cart.totalPrice,
    discount: cart.discount || 0,
    coupon: cart.coupon || null
  });

  await order.save();

  // 5) Update product stock
  for (const item of cart.items) {
    await Product.findByIdAndUpdate(item.product._id, {
      $inc: { stock: -item.quantity, sold: item.quantity }
    });
  }

  // 6) Clear cart
  await Cart.findByIdAndDelete(cart._id);

  // 7) Send confirmation email
  await new Email(req.user, `${req.protocol}://${req.get('host')}/orders/${order._id}`)
    .sendOrderConfirmation(order);

  // 8) Redirect to order confirmation
  res.status(201).redirect(`/orders/${order._id}`);
});