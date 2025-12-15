require('dotenv').config();
const express = require('express');
const path = require('path');
const flash = require('connect-flash');
const morgan = require('morgan');
const csrf = require('csurf');

const { securityHeaders, csrfProtection, apiLimiter, isAuthenticated, isAdmin } = require('./middleware/security');

const app = express();

// Database connection
require('./config/db');

// Session configuration
const sessionMiddleware = require('./config/session');
app.use(sessionMiddleware);

// Security middleware
app.use(securityHeaders);
app.use(csrfProtection);
app.use('/api/', apiLimiter);


// Make CSRF token available to templates
app.use((req, res, next) => {
  res.locals.csrfToken = req.csrfToken();
  next();
});

// Other middleware
app.use(flash());
app.use(morgan('dev'));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(express.static(path.join(__dirname, '../public')));

// View engine setup
app.set('views', path.join(__dirname, 'views'));
app.set('view engine', 'ejs');

// Flash messages middleware
app.use((req, res, next) => {
  res.locals.messages = req.flash();
  res.locals.csrfToken = req.csrfToken();
  res.locals.user = req.session.userId ? { id: req.session.userId, role: req.session.userRole } : null;
  next();
});

// Routes
//app.use('/', require('./routes/main'));
app.use('/auth', require('./routes/auth'));
app.use('/products', require('./routes/products'));
app.use('/dashboard', isAuthenticated, isAdmin, require('./routes/dashboard'));

// Error handling
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).render('error', { title: 'Error', message: 'Something went wrong!' });
});

// 404 handler
app.use((req, res) => {
  res.status(404).render('error', { title: 'Not Found', message: 'Page not found' });
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
