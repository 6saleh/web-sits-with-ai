const Order = require('../models/Order');
const Transaction = require('../models/Transaction');
const AppError = require('../utils/appError');
const catchAsync = require('../utils/catchAsync');
const stripe = require('stripe')(process.env.STRIPE_SECRET_KEY);

exports.processStripePayment = catchAsync(async (req, res, next) => {
  const { paymentIntentId, orderId } = req.body;

  // 1) Verify order exists and belongs to user
  const order = await Order.findOne({
    _id: orderId,
    user: req.user.id
  });
  if (!order) {
    return next(new AppError('Order not found', 404));
  }

  // 2) Retrieve payment intent from Stripe
  const paymentIntent = await stripe.paymentIntents.retrieve(paymentIntentId);

  // 3) Verify payment was successful
  if (paymentIntent.status !== 'succeeded') {
    return next(new AppError('Payment not completed', 400));
  }

  // 4) Verify payment amount matches order total
  if (paymentIntent.amount !== Math.round(order.totalPrice * 100)) {
    return next(new AppError('Payment amount does not match order total', 400));
  }

  // 5) Update order status
  order.paymentStatus = 'completed';
  order.isPaid = true;
  order.paidAt = Date.now();
  order.orderStatus = 'processing';
  await order.save();

  // 6) Create transaction record
  const transaction = await Transaction.create({
    order: order._id,
    user: req.user.id,
    amount: order.totalPrice,
    currency: 'usd',
    paymentMethod: 'stripe',
    paymentGateway: 'stripe',
    transactionId: paymentIntent.id,
    status: 'completed',
    gatewayResponse: paymentIntent
  });

  res.status(200).json({
    status: 'success',
    data: {
      order,
      transaction
    }
  });
});

exports.processPaypalPayment = catchAsync(async (req, res, next) => {
  // Implementation for PayPal payments would go here
  // This would involve verifying PayPal payment and creating order/transaction
});

exports.processCashOnDelivery = catchAsync(async (req, res, next) => {
  const { orderId } = req.body;

  // 1) Verify order exists and belongs to user
  const order = await Order.findOne({
    _id: orderId,
    user: req.user.id
  });
  if (!order) {
    return next(new AppError('Order not found', 404));
  }

  // 2) Update order status
  order.paymentMethod = 'cod';
  order.paymentStatus = 'pending';
  order.orderStatus = 'processing';
  await order.save();

  // 3) Create transaction record
  const transaction = await Transaction.create({
    order: order._id,
    user: req.user.id,
    amount: order.totalPrice,
    currency: 'usd',
    paymentMethod: 'cod',
    paymentGateway: 'manual',
    status: 'pending'
  });

  res.status(200).json({
    status: 'success',
    data: {
      order,
      transaction
    }
  });
});

exports.handleStripeWebhook = catchAsync(async (req, res, next) => {
  const sig = req.headers['stripe-signature'];
  let event;

  try {
    event = stripe.webhooks.constructEvent(
      req.body,
      sig,
      process.env.STRIPE_WEBHOOK_SECRET
    );
  } catch (err) {
    return next(new AppError(`Webhook Error: ${err.message}`, 400));
  }

  // Handle the event
  switch (event.type) {
    case 'payment_intent.succeeded':
      const paymentIntent = event.data.object;
      await handlePaymentSuccess(paymentIntent);
      break;
    case 'payment_intent.payment_failed':
      const failedPayment = event.data.object;
      await handlePaymentFailure(failedPayment);
      break;
    default:
      console.log(`Unhandled event type ${event.type}`);
  }

  res.json({ received: true });
});

async function handlePaymentSuccess(paymentIntent) {
  const orderId = paymentIntent.metadata.orderId;
  
  const order = await Order.findByIdAndUpdate(
    orderId,
    {
      paymentStatus: 'completed',
      isPaid: true,
      paidAt: Date.now(),
      orderStatus: 'processing'
    },
    { new: true }
  ).populate('user');

  if (order) {
    await Transaction.create({
      order: order._id,
      user: order.user._id,
      amount: order.totalPrice,
      currency: 'usd',
      paymentMethod: 'stripe',
      paymentGateway: 'stripe',
      transactionId: paymentIntent.id,
      status: 'completed',
      gatewayResponse: paymentIntent
    });

    await new Email(order.user, `${process.env.FRONTEND_URL}/orders/${order._id}`)
      .sendOrderConfirmation(order);
  }
}

async function handlePaymentFailure(paymentIntent) {
  const orderId = paymentIntent.metadata.orderId;
  
  await Order.findByIdAndUpdate(
    orderId,
    {
      paymentStatus: 'failed',
      orderStatus: 'cancelled'
    }
  );

  await Transaction.create({
    order: orderId,
    amount: paymentIntent.amount / 100,
    currency: paymentIntent.currency,
    paymentMethod: 'stripe',
    paymentGateway: 'stripe',
    transactionId: paymentIntent.id,
    status: 'failed',
    gatewayResponse: paymentIntent
  });
}