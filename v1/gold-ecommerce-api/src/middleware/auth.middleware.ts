// src/middleware/auth.middleware.ts
import { Request, Response, NextFunction } from 'express'; // Import Express types
import { StatusCodes } from 'http-status-codes'; // Import HTTP status codes
import { verifyToken } from '../utils/jwt'; // Import our JWT verification utility
import { sendResponse } from '../utils/sendResponse'; // Import our standardized response utility
import { prisma } from '../config/database'; // Import the Prisma client for database interaction

/**
 * @interface AuthenticatedRequest
 * @extends Request
 * @description Extends the Express Request object to include a `user` property.
 * This is used to store authenticated user's ID after successful token verification.
 * @security Crucial for securely passing authenticated user context down the request chain.
 */
export interface AuthenticatedRequest extends Request {
  user?: { id: string }; // Add a 'user' property with 'id'
}

/**
 * @function authMiddleware
 * @description Middleware to authenticate requests using JWT.
 * It checks for a valid JWT in the Authorization header.
 * If valid, it attaches the user ID to the request object for subsequent middleware/controllers.
 * @param {AuthenticatedRequest} req - The Express request object (extended with `user` property).
 * @param {Response} res - The Express response object.
 * @param {NextFunction} next - The Express next middleware function.
 * @security This is the primary gatekeeper for protected routes. Proper JWT validation
 * and error handling are vital to prevent unauthorized access.
 */
export const authMiddleware = async (
  req: AuthenticatedRequest,
  res: Response,
  next: NextFunction
) => {
  let token: string | undefined;

  // 1. Check if the Authorization header exists and starts with 'Bearer'.
  // This is the standard way to send JWTs in HTTP requests.
  if (req.headers.authorization && req.headers.authorization.startsWith('Bearer')) {
    // Extract the token (removing "Bearer " prefix).
    token = req.headers.authorization.split(' ')[1];
  }

  // 2. If no token is found, or it's malformed, send an Unauthorized response.
  if (!token) {
    return sendResponse(res, StatusCodes.UNAUTHORIZED, {
      success: false,
      message: 'Authentication failed: No token provided or token format is invalid.',
    });
  }

  try {
    // 3. Verify the token using our utility function.
    // This will check the signature, expiration, and integrity.
    const decoded = verifyToken(token);

    // If verification fails (e.g., token expired, invalid signature), decoded will be null.
    if (!decoded || typeof decoded === 'string' || !decoded.id) {
      return sendResponse(res, StatusCodes.UNAUTHORIZED, {
        success: false,
        message: 'Authentication failed: Invalid or expired token.',
      });
    }

    // 4. Look up the user in the database based on the ID from the token.
    // This ensures the user still exists and is active (e.g., not deleted).
    // It also prevents token replay attacks if a user is deactivated/deleted.
    const user = await prisma.user.findUnique({
      where: { id: decoded.id },
      select: { id: true } // Only select the ID for security and performance
    });

    // If no user is found with the ID from the token, send an Unauthorized response.
    if (!user) {
      return sendResponse(res, StatusCodes.UNAUTHORIZED, {
        success: false,
        message: 'Authentication failed: User not found or deactivated.',
      });
    }

    // 5. Attach the user ID to the request object.
    // This makes the user's ID available to subsequent middleware and controllers
    // without needing to re-parse the token.
    req.user = { id: user.id };

    // 6. Call the next middleware or route handler in the chain.
    next();
  } catch (error) {
    // Catch any unexpected errors during token processing (e.g., malformed token that `verifyToken` didn't catch specifically).
    console.error('Auth middleware error:', (error as Error).message);
    return sendResponse(res, StatusCodes.FORBIDDEN, {
      success: false,
      message: 'Authentication failed: Token processing error.',
    });
  }
};
