const mongoose = require('mongoose');
const User = require('./User');
const Product = require('./Product');
const Category = require('./Category');
const Order = require('./Order');
const Cart = require('./Cart');
const Review = require('./Review');
const Address = require('./Address');
const Coupon = require('./Coupon');
const Payment = require('./Payment');
const Transaction = require('./Transaction');

module.exports = {
  User,
  Product,
  Category,
  Order,
  Cart,
  Review,
  Address,
  Coupon,
  Payment,
  Transaction
};