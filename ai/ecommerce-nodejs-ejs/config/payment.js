const stripe = require('stripe')(process.env.STRIPE_SECRET_KEY);

const configureStripe = () => {
  return {
    paymentMethods: ['card'],
    currencies: ['usd', 'eur'],
    createPaymentIntent: async (amount, currency, metadata) => {
      return await stripe.paymentIntents.create({
        amount,
        currency,
        metadata
      });
    }
  };
};

module.exports = configureStripe;