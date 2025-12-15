const helmet = require('helmet');
const csrf = require('csurf');
const rateLimit = require('express-rate-limit');
const { check, validationResult } = require('express-validator');

// Helmet security headers
const securityHeaders = helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'", "'unsafe-inline'", "cdn.tailwindcss.com"],
      styleSrc: ["'self'", "'unsafe-inline'", "cdn.tailwindcss.com"],
      imgSrc: ["'self'", "data:"],
      connectSrc: ["'self'"],
      fontSrc: ["'self'"],
      objectSrc: ["'none'"],
      mediaSrc: ["'self'"]
    }
  },
  hsts: {
    maxAge: 31536000,
    includeSubDomains: true,
    preload: true
  },
  frameguard: {
    action: 'deny'
  }
});

// CSRF protection
const csrfProtection = csrf({ cookie: true });

// Rate limiting
const apiLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // Limit each IP to 100 requests per windowMs
  message: 'Too many requests from this IP, please try again later.'
});

// Authentication middleware
const isAuthenticated = (req, res, next) => {
  if (req.session.userId) {
    return next();
  }
  req.flash('error', 'Please log in to access this page');
  res.redirect('/login');
};

const isAdmin = (req, res, next) => {
  if (req.session.userRole === 'admin') {
    return next();
  }
  req.flash('error', 'You do not have permission to access this page');
  res.redirect('/');
};

// Input validation middleware
const validateProduct = [
  check('name').trim().escape().isLength({ min: 3 }),
  check('description').trim().escape(),
  check('weight').isFloat({ gt: 0 }),
  check('purity').isFloat({ min: 0, max: 100 }),
  check('price').isFloat({ gt: 0 }),
  (req, res, next) => {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      req.flash('error', errors.array().map(e => e.msg).join(', '));
      return res.redirect(req.originalUrl);
    }
    next();
  }
];

module.exports = {
  securityHeaders,
  csrfProtection,
  apiLimiter,
  isAuthenticated,
  isAdmin,
  validateProduct
};
