const AppError = require('../utils/appError');

exports.validatePaymentMethod = (req, res, next) => {
  const validMethods = ['credit_card', 'paypal', 'stripe', 'cod'];
  
  if (!req.body.paymentMethod || !validMethods.includes(req.body.paymentMethod)) {
    return next(new AppError('Invalid payment method', 400));
  }

  next();
};

exports.verifyPaymentIntent = async (req, res, next) => {
  try {
    const stripe = require('stripe')(process.env.STRIPE_SECRET_KEY);
    const paymentIntent = await stripe.paymentIntents.retrieve(req.body.paymentIntentId);

    if (paymentIntent.status !== 'succeeded') {
      return next(new AppError('Payment not completed', 400));
    }

    if (paymentIntent.amount !== Math.round(req.order.totalPrice * 100)) {
      return next(new AppError('Payment amount does not match order total', 400));
    }

    req.paymentIntent = paymentIntent;
    next();
  } catch (err) {
    next(new AppError('Invalid payment intent', 400));
  }
};