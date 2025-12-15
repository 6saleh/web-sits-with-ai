const validator = require('validator');
const AppError = require('./appError');

exports.validateEmail = (email) => {
  if (!validator.isEmail(email)) {
    throw new AppError('Please provide a valid email address', 400);
  }
  return true;
};

exports.validatePassword = (password) => {
  if (!validator.isStrongPassword(password, { 
    minLength: 8, 
    minLowercase: 1, 
    minUppercase: 1, 
    minNumbers: 1, 
    minSymbols: 1 
  })) {
    throw new AppError('Password must be at least 8 characters long and contain at least one lowercase, one uppercase, one number, and one symbol', 400);
  }
  return true;
};

exports.validatePhoneNumber = (phone) => {
  if (!validator.isMobilePhone(phone, 'any', { strictMode: false })) {
    throw new AppError('Please provide a valid phone number', 400);
  }
  return true;
};

exports.validateURL = (url) => {
  if (!validator.isURL(url, { 
    protocols: ['http', 'https'],
    require_protocol: true 
  })) {
    throw new AppError('Please provide a valid URL with http or https protocol', 400);
  }
  return true;
};

exports.validateCreditCard = (cardNumber) => {
  if (!validator.isCreditCard(cardNumber)) {
    throw new AppError('Please provide a valid credit card number', 400);
  }
  return true;
};

exports.validateDate = (date, format = 'YYYY-MM-DD') => {
  if (!validator.isDate(date, { format })) {
    throw new AppError(`Please provide a valid date in ${format} format`, 400);
  }
  return true;
};