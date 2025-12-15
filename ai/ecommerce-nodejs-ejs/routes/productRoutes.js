const express = require('express');
const router = express.Router();
const authController = require('../controllers/authController');
const productController = require('../controllers/productController');
const reviewController = require('../controllers/reviewController');


router.route('/')
  .get(productController.getAllProducts);

router.route('/:id')
  .get(productController.getProduct);

// Reviews
router.route('/:productId/reviews')
  .get(reviewController.getProductReviews)
  .post(
    authController.protect,
    authController.restrictTo('user'),
    reviewController.createReview
  );

router.route('/:productId/reviews/:id')
  .patch(
    authController.protect,
    authController.restrictTo('user'),
    reviewController.updateReview
  )
  .delete(
    authController.protect,
    authController.restrictTo('user'),
    reviewController.deleteReview
  );

module.exports = router;