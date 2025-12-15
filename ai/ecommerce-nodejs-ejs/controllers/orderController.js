const Order = require('../models/Order');
const Cart = require('../models/Cart');
const Product = require('../models/Product');

exports.checkout = async (req, res) => {
  try {
    const cart = await Cart.findOne({ user: req.user._id }).populate('items.product');
    
    if (!cart || cart.items.length === 0) {
      req.flash('error', 'Your cart is empty');
      return res.redirect('/cart');
    }

    // Check product availability
    for (const item of cart.items) {
      const product = await Product.findById(item.product._id);
      if (product.stock < item.quantity) {
        req.flash('error', `Not enough stock for ${product.name}`);
        return res.redirect('/cart');
      }
    }

    // Create order
    const order = new Order({
      user: req.user._id,
      items: cart.items.map(item => ({
        product: item.product._id,
        quantity: item.quantity,
        price: item.product.price
      })),
      total: cart.totalPrice,
      shippingAddress: req.user.address || req.body.shippingAddress,
      paymentMethod: req.body.paymentMethod || 'Credit Card'
    });

    await order.save();

    // Update product stock
    for (const item of cart.items) {
      await Product.findByIdAndUpdate(item.product._id, {
        $inc: { stock: -item.quantity }
      });
    }

    // Clear cart
    await Cart.findByIdAndDelete(cart._id);

    // Send confirmation email (would be implemented in emailService)
    // await emailService.sendOrderConfirmation(req.user, order);

    req.flash('success', 'Order placed successfully');
    res.redirect(`/orders/${order._id}`);
  } catch (err) {
    console.error(err);
    req.flash('error', 'Something went wrong during checkout');
    res.redirect('/cart');
  }
};

exports.getOrder = async (req, res) => {
  try {
    const order = await Order.findById(req.params.id)
      .populate('user')
      .populate('items.product');
    
    if (!order) {
      req.flash('error', 'Order not found');
      return res.redirect('/orders');
    }

    // Ensure user can only view their own orders unless admin
    if (order.user._id.toString() !== req.user._id.toString() && !req.user.isAdmin) {
      req.flash('error', 'Unauthorized access');
      return res.redirect('/orders');
    }

    res.render('orders/view', { order });
  } catch (err) {
    console.error(err);
    req.flash('error', 'Something went wrong');
    res.redirect('/orders');
  }
};

exports.getUserOrders = async (req, res) => {
  try {
    const orders = await Order.find({ user: req.user._id })
      .sort({ createdAt: -1 })
      .populate('items.product');
    
    res.render('orders/list', { orders });
  } catch (err) {
    console.error(err);
    req.flash('error', 'Something went wrong');
    res.redirect('/');
  }
};