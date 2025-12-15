const express = require('express');
const router = express.Router();
const authController = require('../controllers/authController');
const { validateRequest } = require('../middlewares/csrfMiddleware');

router.route('/signup').get(authController.getSignupForm)
router.post('/signup', validateRequest, authController.signup);
router.route('/login').get(authController.getLoginForm) 
router.post('/login', validateRequest, authController.login);
router.get('/logout', authController.logout);

router.post('/forgot-password', validateRequest, authController.forgotPassword);
router.patch('/reset-password/:token', validateRequest, authController.resetPassword);

router.patch('/update-password', 
  authController.protect, 
  validateRequest, 
  authController.updatePassword
);

module.exports = router;