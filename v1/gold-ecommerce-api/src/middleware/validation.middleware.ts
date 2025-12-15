// src/middleware/validation.middleware.ts
import { Request, Response, NextFunction } from 'express'; // Import Express types
import { body, validationResult, check } from 'express-validator'; // Import validation functions from express-validator
import { StatusCodes } from 'http-status-codes'; // Import HTTP status codes
import { sendResponse } from '../utils/sendResponse'; // Import standardized response utility
import validator from 'validator'; // Import the validator library directly for custom checks

/**
 * @description An array of validation rules for user registration.
 * Each rule defines a validation check for a specific field.
 * @security Input validation is fundamental to preventing various attacks
 * like SQL Injection, XSS, and buffer overflows. It ensures data integrity.
 */
export const registerValidationRules = [
  // Check 'name' field: must not be empty.
  body('name')
    .notEmpty().withMessage('Name is required.')
    .isLength({ min: 3, max: 50 }).withMessage('Name must be between 3 and 50 characters.'),

  // Check 'email' field: must be a valid email and not empty.
  body('email')
    .notEmpty().withMessage('Email is required.')
    .isEmail().withMessage('Invalid email format.')
    .custom(value => validator.isEmail(value)).withMessage('Email is not valid.'), // Redundant with isEmail but shows custom

  // Check 'password' field: must meet complexity requirements.
  // Using custom validation for stronger password policies.
  body('password')
    .notEmpty().withMessage('Password is required.')
    .isLength({ min: 8 }).withMessage('Password must be at least 8 characters long.')
    .matches(/[A-Z]/).withMessage('Password must contain at least one uppercase letter.')
    .matches(/[a-z]/).withMessage('Password must contain at least one lowercase letter.')
    .matches(/[0-9]/).withMessage('Password must contain at least one number.')
    .matches(/[^A-Za-z0-9]/).withMessage('Password must contain at least one special character.'),
];

/**
 * @description An array of validation rules for user login.
 */
export const loginValidationRules = [
  body('email').notEmpty().withMessage('Email is required.').isEmail().withMessage('Invalid email format.'),
  body('password').notEmpty().withMessage('Password is required.'),
];

/**
 * @description An array of validation rules for changing user password.
 */
export const changePasswordValidationRules = [
  body('currentPassword').notEmpty().withMessage('Current password is required.'),
  body('newPassword')
    .notEmpty().withMessage('New password is required.')
    .isLength({ min: 8 }).withMessage('New password must be at least 8 characters long.')
    .matches(/[A-Z]/).withMessage('New password must contain at least one uppercase letter.')
    .matches(/[a-z]/).withMessage('New password must contain at least one lowercase letter.')
    .matches(/[0-9]/).withMessage('New password must contain at least one number.')
    .matches(/[^A-Za-z0-9]/).withMessage('New password must contain at least one special character.'),
  body('confirmNewPassword')
    .notEmpty().withMessage('Confirm new password is required.')
    .custom((value, { req }) => {
      if (value !== req.body.newPassword) {
        throw new Error('New password and confirm new password do not match.');
      }
      return true;
    }),
];

/**
 * @description An array of validation rules for creating an order.
 * Ensures the 'items' array is present and contains valid product objects.
 */
export const createOrderValidationRules = [
  // Check if 'items' array exists and is not empty.
  body('items')
    .isArray().withMessage('Items must be an array.')
    .notEmpty().withMessage('Order must contain at least one item.'),

  // Iterate over each item in the 'items' array and apply nested validations.
  body('items.*.product_id') // Apply to each product_id within the items array
    .notEmpty().withMessage('Product ID is required for each item.')
    .isInt({ min: 1 }).withMessage('Product ID must be a positive integer.'), // Assuming product IDs are integers

  body('items.*.quantity') // Apply to each quantity within the items array
    .notEmpty().withMessage('Quantity is required for each item.')
    .isInt({ min: 1 }).withMessage('Quantity must be a positive integer.'),
];


/**
 * @function validate
 * @description Middleware that checks for validation errors collected by express-validator rules.
 * If errors are found, it sends a 400 Bad Request response with the error details.
 * @param {Request} req - The Express request object.
 * @param {Response} res - The Express response object.
 * @param {NextFunction} next - The Express next middleware function.
 * @security By catching validation errors early, we prevent invalid data from reaching
 * our business logic and database, thus reducing attack surface.
 */
export const validate = (req: Request, res: Response, next: NextFunction) => {
  // Collect validation errors from the request
  const errors = validationResult(req);

  // If there are validation errors, return a 400 Bad Request response.
  if (!errors.isEmpty()) {
    return sendResponse(res, StatusCodes.BAD_REQUEST, {
      success: false,
      message: 'Validation failed.',
      error: errors.array(), // Send the array of validation errors to the client
    });
  }
  // If no validation errors, proceed to the next middleware or route handler.
  next();
};
