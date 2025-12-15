const User = require('../models/User');
const AppError = require('../utils/appError');
const APIFeatures = require('../utils/apiFeatures');
const emailService = require('./emailService');
const crypto = require('crypto');

exports.getAllUsers = async (query) => {
  const features = new APIFeatures(User.find(), query)
    .filter()
    .sort()
    .limitFields()
    .paginate();

  const users = await features.query;
  return users;
};

exports.getUserById = async (id) => {
  const user = await User.findById(id);
  if (!user) {
    throw new AppError('User not found', 404);
  }
  return user;
};

exports.createUser = async (userData) => {
  const user = await User.create(userData);
  return user;
};

exports.updateUser = async (id, userData) => {
  const user = await User.findByIdAndUpdate(
    id,
    userData,
    {
      new: true,
      runValidators: true
    }
  );

  if (!user) {
    throw new AppError('User not found', 404);
  }

  return user;
};

exports.deleteUser = async (id) => {
  const user = await User.findByIdAndDelete(id);
  if (!user) {
    throw new AppError('User not found', 404);
  }
};

exports.getUserProfile = async (id) => {
  const user = await User.findById(id)
    .populate('addresses')
    .populate({
      path: 'orders',
      options: { sort: { createdAt: -1 }, limit: 5 }
    })
    .populate({
      path: 'wishlist',
      select: 'name price images'
    });

  if (!user) {
    throw new AppError('User not found', 404);
  }

  return user;
};

exports.updatePassword = async (userId, currentPassword, newPassword) => {
  const user = await User.findById(userId).select('+password');
  
  if (!(await user.correctPassword(currentPassword, user.password))) {
    throw new AppError('Your current password is wrong', 401);
  }

  user.password = newPassword;
  user.passwordConfirm = undefined;
  await user.save();

  return user;
};

exports.forgotPassword = async (email) => {
  // 1) Get user based on POSTed email
  const user = await User.findOne({ email });
  if (!user) {
    throw new AppError('There is no user with that email address', 404);
  }

  // 2) Generate the random reset token
  const resetToken = user.createPasswordResetToken();
  await user.save({ validateBeforeSave: false });

  // 3) Send it to user's email
  try {
    const resetURL = `${req.protocol}://${req.get('host')}/auth/reset-password/${resetToken}`;
    await new emailService(user, resetURL).sendPasswordReset();

    return resetToken;
  } catch (err) {
    user.passwordResetToken = undefined;
    user.passwordResetExpires = undefined;
    await user.save({ validateBeforeSave: false });

    throw new AppError('There was an error sending the email. Try again later!', 500);
  }
};

exports.resetPassword = async (token, newPassword) => {
  // 1) Get user based on the token
  const hashedToken = crypto
    .createHash('sha256')
    .update(token)
    .digest('hex');

  const user = await User.findOne({
    passwordResetToken: hashedToken,
    passwordResetExpires: { $gt: Date.now() }
  });

  // 2) If token has not expired, and there is user, set the new password
  if (!user) {
    throw new AppError('Token is invalid or has expired', 400);
  }

  user.password = newPassword;
  user.passwordConfirm = undefined;
  user.passwordResetToken = undefined;
  user.passwordResetExpires = undefined;
  await user.save();

  return user;
};