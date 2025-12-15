const crypto = require('crypto');
const AppError = require('./appError');

exports.filterObj = (obj, ...allowedFields) => {
  const newObj = {};
  Object.keys(obj).forEach(el => {
    if (allowedFields.includes(el)) newObj[el] = obj[el];
  });
  return newObj;
};

exports.generateRandomToken = (bytes = 32) => {
  return crypto.randomBytes(bytes).toString('hex');
};

exports.calculateDiscountedPrice = (price, discountPercentage) => {
  if (discountPercentage < 0 || discountPercentage > 100) {
    throw new AppError('Discount percentage must be between 0 and 100', 400);
  }
  return price * (1 - discountPercentage / 100);
};

exports.formatCurrency = (amount, currency = 'USD', locale = 'en-US') => {
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: currency
  }).format(amount);
};

exports.createSlug = (str) => {
  return str
    .toLowerCase()
    .trim()
    .replace(/[^\w\s-]/g, '')
    .replace(/[\s_-]+/g, '-')
    .replace(/^-+|-+$/g, '');
};

exports.paginate = (query, page = 1, limit = 10) => {
  const skip = (page - 1) * limit;
  return query.skip(skip).limit(limit);
};