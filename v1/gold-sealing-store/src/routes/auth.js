const express = require('express');
const router = express.Router();
const bcrypt = require('bcryptjs');
const { check, validationResult } = require('express-validator');
const { query } = require('../config/db');

// Signup Page
router.get('/signup', (req, res) => {
  res.render('auth/signup', { title: 'Sign Up' });
});

// Signup Handler
router.post('/signup', [
  check('username').isLength({ min: 3 }).trim().escape(),
  check('email').isEmail().normalizeEmail(),
  check('password').isLength({ min: 8 })
], async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).render('auth/signup', { 
      title: 'Sign Up',
      errors: errors.array(),
      formData: req.body
    });
  }

  try {
    const { username, email, password } = req.body;
    const hashedPassword = await bcrypt.hash(password, 12);
    
    await query(
      'INSERT INTO users (username, email, password_hash) VALUES ($1, $2, $3)',
      [username, email, hashedPassword]
    );
    
    req.flash('success', 'Registration successful! Please log in.');
    res.redirect('/login');
  } catch (err) {
    console.error(err);
    req.flash('error', 'Registration failed. Username or email may already exist.');
    res.redirect('/signup');
  }
});

// Login Page
router.get('/login', (req, res) => {
  res.render('auth/login', { title: 'Login' });
});

// Login Handler
router.post('/login', async (req, res) => {
  try {
    const { username, password } = req.body;
    const result = await query('SELECT * FROM users WHERE username = $1', [username]);
    
    if (result.rows.length === 0) {
      req.flash('error', 'Invalid username or password');
      return res.redirect('/login');
    }
    
    const user = result.rows[0];
    const isMatch = await bcrypt.compare(password, user.password_hash);
    
    if (!isMatch) {
      req.flash('error', 'Invalid username or password');
      return res.redirect('/login');
    }
    
    req.session.userId = user.id;
    req.session.userRole = user.role;
    req.flash('success', 'Logged in successfully');
    res.redirect(user.role === 'admin' ? '/dashboard' : '/');
    
  } catch (err) {
    console.error(err);
    req.flash('error', 'Login failed');
    res.redirect('/login');
  }
});

// Logout Handler
router.get('/logout', (req, res) => {
  req.session.destroy(err => {
    if (err) {
      console.error(err);
    }
    res.redirect('/');
  });
});

module.exports = router;
