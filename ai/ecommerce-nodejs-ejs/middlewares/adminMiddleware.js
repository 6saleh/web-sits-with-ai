const AppError = require('../utils/appError');

exports.restrictToAdmin = (req, res, next) => {
  if (!req.user || req.user.role !== 'admin') {
    return next(new AppError('You do not have permission to perform this action', 403));
  }
  next();
};

exports.checkAdminPrivileges = (requiredPrivileges) => {
  return (req, res, next) => {
    if (!req.user || req.user.role !== 'admin' || 
        (requiredPrivileges && !requiredPrivileges.every(p => req.user.privileges.includes(p)))) {
      return next(new AppError('Insufficient privileges to perform this action', 403));
    }
    next();
  };
};