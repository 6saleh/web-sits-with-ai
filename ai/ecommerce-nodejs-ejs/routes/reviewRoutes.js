const express = require('express');
const router = express.Router();
const reviewController = require('../controllers/reviewController');
const { isAuthenticated } = require('../middlewares/authMiddleware');
const { validateRequest } = require('../middlewares/csrfMiddleware');

router.use(isAuthenticated);

router.route('/')
  .get(reviewController.getAllReviews);

router.route('/:id')
  .patch(validateRequest, reviewController.updateReview)
  .delete(validateRequest, reviewController.deleteReview);

module.exports = router;