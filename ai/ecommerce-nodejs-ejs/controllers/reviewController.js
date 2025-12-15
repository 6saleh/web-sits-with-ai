const Review = require('../models/Review');
const Product = require('../models/Product');
const AppError = require('../utils/appError');
const catchAsync = require('../utils/catchAsync');

exports.getAllReviews = catchAsync(async (req, res, next) => {
  const reviews = await Review.find()
    .populate('user', 'firstName lastName avatar')
    .populate('product', 'name');

  res.status(200).json({
    status: 'success',
    results: reviews.length,
    data: {
      reviews
    }
  });
});

exports.getProductReviews = catchAsync(async (req, res, next) => {
  const reviews = await Review.find({ product: req.params.productId })
    .populate('user', 'firstName lastName avatar');

  res.status(200).json({
    status: 'success',
    results: reviews.length,
    data: {
      reviews
    }
  });
});

exports.createReview = catchAsync(async (req, res, next) => {
  // 1) Check if user has purchased the product
  const hasPurchased = await Order.exists({
    user: req.user.id,
    'items.product': req.params.productId,
    orderStatus: 'delivered'
  });

  if (!hasPurchased) {
    return next(new AppError('You can only review products you have purchased', 403));
  }

  // 2) Check if user has already reviewed the product
  const existingReview = await Review.findOne({
    user: req.user.id,
    product: req.params.productId
  });

  if (existingReview) {
    return next(new AppError('You have already reviewed this product', 400));
  }

  // 3) Create review
  const review = await Review.create({
    user: req.user.id,
    product: req.params.productId,
    rating: req.body.rating,
    comment: req.body.comment
  });

  // 4) Update product rating
  await updateProductRating(req.params.productId);

  res.status(201).json({
    status: 'success',
    data: {
      review
    }
  });
});

exports.updateReview = catchAsync(async (req, res, next) => {
  const review = await Review.findOneAndUpdate(
    {
      _id: req.params.id,
      user: req.user.id
    },
    req.body,
    {
      new: true,
      runValidators: true
    }
  );

  if (!review) {
    return next(new AppError('Review not found or you are not authorized to update it', 404));
  }

  // Update product rating
  await updateProductRating(review.product);

  res.status(200).json({
    status: 'success',
    data: {
      review
    }
  });
});

exports.deleteReview = catchAsync(async (req, res, next) => {
  const review = await Review.findOneAndDelete({
    _id: req.params.id,
    user: req.user.id
  });

  if (!review) {
    return next(new AppError('Review not found or you are not authorized to delete it', 404));
  }

  // Update product rating
  await updateProductRating(review.product);

  res.status(204).json({
    status: 'success',
    data: null
  });
});

async function updateProductRating(productId) {
  const stats = await Review.aggregate([
    {
      $match: { product: productId }
    },
    {
      $group: {
        _id: '$product',
        nRating: { $sum: 1 },
        avgRating: { $avg: '$rating' }
      }
    }
  ]);

  if (stats.length > 0) {
    await Product.findByIdAndUpdate(productId, {
      ratingsQuantity: stats[0].nRating,
      ratingsAverage: stats[0].avgRating
    });
  } else {
    await Product.findByIdAndUpdate(productId, {
      ratingsQuantity: 0,
      ratingsAverage: 4.5
    });
  }
}