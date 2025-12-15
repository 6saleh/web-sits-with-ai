const mongoose = require('mongoose');
const AppError = require('../utils/appError');

const orderItemSchema = new mongoose.Schema({
  product: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Product',
    required: [true, 'Order item must belong to a product']
  },
  quantity: {
    type: Number,
    required: [true, 'Order item must have a quantity'],
    min: [1, 'Quantity must be at least 1']
  },
  price: {
    type: Number,
    required: [true, 'Order item must have a price'],
    min: [0, 'Price must be positive']
  },
  total: {
    type: Number,
    required: [true, 'Order item must have a total'],
    min: [0, 'Total must be positive']
  }
}, { timestamps: true });

const orderSchema = new mongoose.Schema({
  user: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: [true, 'Order must belong to a user']
  },
  items: [orderItemSchema],
  shippingAddress: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Address',
    required: [true, 'Order must have a shipping address']
  },
  paymentMethod: {
    type: String,
    required: [true, 'Order must have a payment method'],
    enum: {
      values: ['credit_card', 'paypal', 'stripe', 'cod'],
      message: 'Payment method is either: credit_card, paypal, stripe, cod'
    }
  },
  paymentStatus: {
    type: String,
    required: true,
    enum: {
      values: ['pending', 'completed', 'failed', 'refunded'],
      message: 'Payment status is either: pending, completed, failed, refunded'
    },
    default: 'pending'
  },
  orderStatus: {
    type: String,
    required: true,
    enum: {
      values: ['pending', 'processing', 'shipped', 'delivered', 'cancelled'],
      message: 'Order status is either: pending, processing, shipped, delivered, cancelled'
    },
    default: 'pending'
  },
  shippingPrice: {
    type: Number,
    required: true,
    default: 0,
    min: [0, 'Shipping price must be positive']
  },
  taxPrice: {
    type: Number,
    required: true,
    default: 0,
    min: [0, 'Tax price must be positive']
  },
  totalPrice: {
    type: Number,
    required: true,
    min: [0, 'Total price must be positive']
  },
  coupon: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Coupon'
  },
  discount: {
    type: Number,
    default: 0,
    min: [0, 'Discount must be positive']
  },
  isPaid: {
    type: Boolean,
    required: true,
    default: false
  },
  paidAt: {
    type: Date
  },
  isDelivered: {
    type: Boolean,
    required: true,
    default: false
  },
  deliveredAt: {
    type: Date
  }
}, {
  timestamps: true,
  toJSON: { virtuals: true },
  toObject: { virtuals: true }
});

// Calculate total before saving
orderSchema.pre('save', async function(next) {
  if (this.isModified('items') || this.isNew) {
    const itemsTotal = this.items.reduce((sum, item) => sum + item.total, 0);
    this.totalPrice = itemsTotal + this.shippingPrice + this.taxPrice - this.discount;
  }
  next();
});

// Validate stock before saving
orderSchema.pre('save', async function(next) {
  if (this.isModified('items') || this.isNew) {
    for (const item of this.items) {
      const product = await mongoose.model('Product').findById(item.product);
      if (product.stock < item.quantity) {
        return next(new AppError(`Not enough stock for ${product.name}`, 400));
      }
    }
  }
  next();
});

// Update product stock after order is placed
orderSchema.post('save', async function(doc, next) {
  if (doc.orderStatus === 'processing') {
    for (const item of doc.items) {
      await mongoose.model('Product').findByIdAndUpdate(
        item.product,
        { $inc: { stock: -item.quantity, sold: item.quantity } }
      );
    }
  }
  next();
});

// Query middleware to populate user and items
orderSchema.pre(/^find/, function(next) {
  this.populate('user', 'firstName lastName email')
      .populate('items.product', 'name price images');
  next();
});

const Order = mongoose.model('Order', orderSchema);

module.exports = Order;