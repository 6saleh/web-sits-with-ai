const express = require('express');
const router = express.Router();
const { query } = require('../config/db');
const { validateProduct } = require('../middleware/security');

// Dashboard home
router.get('/', async (req, res) => {
  try {
    const [products, users, orders] = await Promise.all([
      query('SELECT COUNT(*) FROM products'),
      query('SELECT COUNT(*) FROM users'),
      query('SELECT COUNT(*) FROM orders WHERE status = $1', ['completed'])
    ]);
    
    res.render('dashboard/index', {
      title: 'Dashboard',
      productCount: parseInt(products.rows[0].count),
      userCount: parseInt(users.rows[0].count),
      orderCount: parseInt(orders.rows[0].count)
    });
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to load dashboard');
    res.redirect('/dashboard');
  }
});

// Product management
router.get('/products', async (req, res) => {
  try {
    const result = await query('SELECT * FROM products ORDER BY created_at DESC');
    res.render('dashboard/products', {
      title: 'Manage Products',
      products: result.rows
    });
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to load products');
    res.redirect('/dashboard');
  }
});

// Add product form
router.get('/products/add', (req, res) => {
  res.render('dashboard/product-form', {
    title: 'Add New Product',
    product: null,
    formAction: '/dashboard/products/add'
  });
});

// Add product handler
router.post('/products/add', validateProduct, async (req, res) => {
  try {
    const { name, description, weight, purity, price, stock_quantity } = req.body;
    await query(
      `INSERT INTO products 
       (name, description, weight, purity, price, stock_quantity, created_by) 
       VALUES ($1, $2, $3, $4, $5, $6, $7)`,
      [name, description, parseFloat(weight), parseFloat(purity), parseFloat(price), parseInt(stock_quantity), req.session.userId]
    );
    req.flash('success', 'Product added successfully');
    res.redirect('/dashboard/products');
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to add product');
    res.redirect('/dashboard/products/add');
  }
});

// Edit product form
router.get('/products/edit/:id', async (req, res) => {
  try {
    const result = await query('SELECT * FROM products WHERE id = $1', [req.params.id]);
    if (result.rows.length === 0) {
      req.flash('error', 'Product not found');
      return res.redirect('/dashboard/products');
    }
    res.render('dashboard/product-form', {
      title: 'Edit Product',
      product: result.rows[0],
      formAction: `/dashboard/products/edit/${req.params.id}`
    });
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to load product for editing');
    res.redirect('/dashboard/products');
  }
});

// Edit product handler
router.post('/products/edit/:id', validateProduct, async (req, res) => {
  try {
    const { name, description, weight, purity, price, stock_quantity } = req.body;
    await query(
      `UPDATE products SET 
       name = $1, description = $2, weight = $3, purity = $4, 
       price = $5, stock_quantity = $6, updated_at = NOW() 
       WHERE id = $7`,
      [name, description, parseFloat(weight), parseFloat(purity), parseFloat(price), parseInt(stock_quantity), req.params.id]
    );
    req.flash('success', 'Product updated successfully');
    res.redirect('/dashboard/products');
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to update product');
    res.redirect(`/dashboard/products/edit/${req.params.id}`);
  }
});

// Delete product
router.post('/products/delete/:id', async (req, res) => {
  try {
    await query('DELETE FROM products WHERE id = $1', [req.params.id]);
    req.flash('success', 'Product deleted successfully');
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to delete product');
  }
  res.redirect('/dashboard/products');
});

// User management
router.get('/users', async (req, res) => {
  try {
    const result = await query('SELECT id, username, email, role, created_at FROM users ORDER BY created_at DESC');
    res.render('dashboard/users', {
      title: 'Manage Users',
      users: result.rows
    });
  } catch (err) {
    console.error(err);
    req.flash('error', 'Failed to load users');
    res.redirect('/dashboard');
  }
});

module.exports = router;
