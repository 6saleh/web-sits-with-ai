const express = require('express');
const router = express.Router();
const { isAuthenticated } = require('../middleware/security');
const { query } = require('../config/db');

// Product listing
router.get('/', async (req, res) => {
  try {
    const result = await query('SELECT * FROM products ORDER BY created_at DESC');
    res.render('products/list', { 
      title: 'Our Gold Collection',
      products: result.rows 
    });
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to load products');
    res.redirect('/');
  }
});

// Product details
router.get('/:id', async (req, res) => {
  try {
    const result = await query('SELECT * FROM products WHERE id = $1', [req.params.id]);
    if (result.rows.length === 0) {
      req.flash('error', 'Product not found');
      return res.redirect('/products');
    }
    res.render('products/detail', { 
      title: result.rows[0].name,
      product: result.rows[0]
    });
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to load product details');
    res.redirect('/products');
  }
});

// Add to cart (protected route)
router.post('/:id/cart', isAuthenticated, async (req, res) => {
  // Implementation for adding to cart
});

module.exports = router;
