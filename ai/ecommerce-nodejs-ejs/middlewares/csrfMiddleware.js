const { validationResult } = require('express-validator');
const AppError = require('../utils/appError');

exports.validateCSRF = (req, res, next) => {
  if (req.method === 'GET' || req.method === 'HEAD' || req.method === 'OPTIONS') {
    return next();
  }

  if (!req.headers['x-csrf-token'] || req.headers['x-csrf-token'] !== req.csrfToken()) {
    return next(new AppError('Invalid CSRF token', 403));
  }

  next();
};

exports.validateRequest = (validations) => {
  return async (req, res, next) => {
    await Promise.all(validations.map(validation => validation.run(req)));

    const errors = validationResult(req);
    if (errors.isEmpty()) {
      return next();
    }

    const errorMessages = errors.array().map(err => err.msg);
    next(new AppError(errorMessages.join(', '), 400));
  };
};