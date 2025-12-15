const AppError = require('./appError');

const catchAsync = (fn, errorMessage = 'Something went wrong') => {
  return async (req, res, next) => {
    try {
      await fn(req, res, next);
    } catch (err) {
      // Log error for development
      console.error('ERROR 💥:', err);
      
      // Handle specific error types
      if (err.name === 'ValidationError') {
        return next(new AppError(err.message, 400));
      }
      if (err.code === 11000) {
        return next(new AppError('Duplicate field value', 400));
      }
      
      // Default error handling
      next(new AppError(errorMessage, 500));
    }
  };
};

module.exports = catchAsync;