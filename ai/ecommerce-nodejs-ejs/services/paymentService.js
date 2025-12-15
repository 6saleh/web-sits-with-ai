const stripe = require('stripe')(process.env.STRIPE_SECRET_KEY);
const Order = require('../models/Order');
const AppError = require('../utils/appError');
const emailService = require('./emailService');

exports.createPaymentIntent = async (orderId) => {
  try {
    const order = await Order.findById(orderId).populate('user');
    
    if (!order) {
      throw new AppError('Order not found', 404);
    }

    if (order.paymentStatus !== 'pending') {
      throw new AppError('Payment already processed', 400);
    }

    const paymentIntent = await stripe.paymentIntents.create({
      amount: Math.round(order.totalPrice * 100), // Convert to cents
      currency: 'usd',
      metadata: { orderId: order._id.toString() },
      description: `Payment for order #${order._id}`,
      shipping: {
        name: order.user.firstName + ' ' + order.user.lastName,
        address: {
          line1: order.shippingAddress.street,
          city: order.shippingAddress.city,
          state: order.shippingAddress.state,
          postal_code: order.shippingAddress.zipCode,
          country: order.shippingAddress.country
        }
      }
    });

    return {
      clientSecret: paymentIntent.client_secret,
      amount: paymentIntent.amount / 100,
      currency: paymentIntent.currency
    };
  } catch (err) {
    throw err;
  }
};

exports.handleStripeWebhook = async (payload, sig) => {
  let event;
  
  try {
    event = stripe.webhooks.constructEvent(
      payload,
      sig,
      process.env.STRIPE_WEBHOOK_SECRET
    );
  } catch (err) {
    throw new AppError(`Webhook Error: ${err.message}`, 400);
  }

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

  return { received: true };
};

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
    await emailService.sendOrderConfirmation(order.user, order);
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
}