const User = require('../../models/User');
const Order = require('../../models/Order');
const Product = require('../../models/Product');
const AppError = require('../../utils/appError');
const catchAsync = require('../../utils/catchAsync');

exports.getDashboardStats = catchAsync(async (req, res, next) => {
  const stats = await Promise.all([
    User.countDocuments(),
    Product.countDocuments(),
    Order.countDocuments(),
    Order.aggregate([
      {
        $group: {
          _id: null,
          totalSales: { $sum: '$totalPrice' },
          avgOrderValue: { $avg: '$totalPrice' }
        }
      }
    ]),
    Order.aggregate([
      {
        $group: {
          _id: { $dateToString: { format: '%Y-%m-%d', date: '$createdAt' } },
          orders: { $sum: 1 },
          revenue: { $sum: '$totalPrice' }
        }
      },
      { $sort: { _id: 1 } },
      { $limit: 7 }
    ])
  ]);

  res.status(200).json({
    status: 'success',
    data: {
      users: stats[0],
      products: stats[1],
      orders: stats[2],
      sales: stats[3][0] || { totalSales: 0, avgOrderValue: 0 },
      recentSales: stats[4]
    }
  });
});

exports.getAllUsers = catchAsync(async (req, res, next) => {
  const users = await User.find().select('-password -passwordChangedAt');

  res.status(200).json({
    status: 'success',
    results: users.length,
    data: {
      users
    }
  });
});

exports.updateUser = catchAsync(async (req, res, next) => {
  const user = await User.findByIdAndUpdate(
    req.params.id,
    req.body,
    {
      new: true,
      runValidators: true
    }
  ).select('-password -passwordChangedAt');

  if (!user) {
    return next(new AppError('No user found with that ID', 404));
  }

  res.status(200).json({
    status: 'success',
    data: {
      user
    }
  });
});

exports.deleteUser = catchAsync(async (req, res, next) => {
  const user = await User.findByIdAndDelete(req.params.id);

  if (!user) {
    return next(new AppError('No user found with that ID', 404));
  }

  res.status(204).json({
    status: 'success',
    data: null
  });
});