const Cart = require('../models/Cart');
const Product = require('../models/Product');

exports.getCart = async (req, res) => {
  try {
    const cart = await Cart.findOne({ user: req.user._id }).populate('items.product');
    res.render('cart/view', { cart });
  } catch (err) {
    console.error(err);
    res.redirect('/');
  }
};

exports.addToCart = async (req, res) => {
  const { productId, quantity = 1 } = req.body;
  
  try {
    const product = await Product.findById(productId);
    if (!product) {
      req.flash('error', 'Product not found');
      return res.redirect('back');
    }

    let cart = await Cart.findOne({ user: req.user._id });

    if (!cart) {
      cart = new Cart({
        user: req.user._id,
        items: []
      });
    }

    const itemIndex = cart.items.findIndex(item => item.product.toString() === productId);

    if (itemIndex > -1) {
      cart.items[itemIndex].quantity += parseInt(quantity);
    } else {
      cart.items.push({ product: productId, quantity: parseInt(quantity) });
    }

    await cart.save();
    req.flash('success', 'Product added to cart');
    res.redirect('back');
  } catch (err) {
    console.error(err);
    req.flash('error', 'Something went wrong');
    res.redirect('back');
  }
};

exports.updateCartItem = async (req, res) => {
  const { itemId, quantity } = req.body;
  
  try {
    const cart = await Cart.findOne({ user: req.user._id });
    
    if (!cart) {
      req.flash('error', 'Cart not found');
      return res.redirect('/cart');
    }

    const itemIndex = cart.items.findIndex(item => item._id.toString() === itemId);

    if (itemIndex > -1) {
      if (quantity <= 0) {
        cart.items.splice(itemIndex, 1);
      } else {
        cart.items[itemIndex].quantity = parseInt(quantity);
      }
      await cart.save();
      req.flash('success', 'Cart updated');
    }

    res.redirect('/cart');
  } catch (err) {
    console.error(err);
    req.flash('error', 'Something went wrong');
    res.redirect('/cart');
  }
};

exports.removeFromCart = async (req, res) => {
  const { itemId } = req.params;
  
  try {
    const cart = await Cart.findOne({ user: req.user._id });
    
    if (!cart) {
      req.flash('error', 'Cart not found');
      return res.redirect('/cart');
    }

    cart.items = cart.items.filter(item => item._id.toString() !== itemId);
    await cart.save();
    
    req.flash('success', 'Item removed from cart');
    res.redirect('/cart');
  } catch (err) {
    console.error(err);
    req.flash('error', 'Something went wrong');
    res.redirect('/cart');
  }
};

exports.clearCart = async (req, res) => {
  try {
    await Cart.findOneAndDelete({ user: req.user._id });
    req.flash('success', 'Cart cleared');
    res.redirect('/cart');
  } catch (err) {
    console.error(err);
    req.flash('error', 'Something went wrong');
    res.redirect('/cart');
  }
};