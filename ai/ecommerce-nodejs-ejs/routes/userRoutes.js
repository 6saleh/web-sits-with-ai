const express = require('express');
const router = express.Router();
const userController = require('../controllers/userController');
const { isAuthenticated } = require('../middlewares/authMiddleware');
const { validateRequest } = require('../middlewares/csrfMiddleware');
const { upload, uploadToCloudinary } = require('../middlewares/uploadMiddleware');

router.use(isAuthenticated);

router.get('/me', userController.getMe);
router.patch('/update-me', 
  validateRequest,
  upload.single('avatar'),
  uploadToCloudinary('avatar', 'users'),
  userController.updateMe
);
router.delete('/delete-me', validateRequest, userController.deleteMe);

// Addresses
router.route('/addresses')
  .get(userController.getUserAddresses)
  .post(validateRequest, userController.createAddress);

router.route('/addresses/:id')
  .patch(validateRequest, userController.updateAddress)
  .delete(validateRequest, userController.deleteAddress);

// Wishlist
router.route('/wishlist')
  .get(userController.getWishlist);

router.route('/wishlist/:productId')
  .post(validateRequest, userController.addToWishlist)
  .delete(validateRequest, userController.removeFromWishlist);

module.exports = router;