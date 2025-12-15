// src/utils/jwt.ts
import jwt from 'jsonwebtoken'; // Import jsonwebtoken library
import { Types } from 'mongoose'; // Assuming you might use Mongoose Types, but for Prisma, it's just 'string' or 'number'
                                 // For Prisma, we typically just use the actual ID type (string for UUID, number for integer)

// Ensure JWT_SECRET and JWT_EXPIRES_IN are loaded from environment variables.
// These are critical for the security of your tokens.
const JWT_SECRET = process.env.JWT_SECRET as string;
const JWT_EXPIRES_IN = process.env.JWT_EXPIRES_IN as string;

// Validate that JWT_SECRET is present. It's a critical security risk if not.
if (!JWT_SECRET) {
  console.error('FATAL ERROR: JWT_SECRET is not defined in environment variables.');
  // Exit the process if a critical environment variable is missing in production.
  // In development, you might just warn.
  if (process.env.NODE_ENV !== 'development') {
    process.exit(1);
  }
}

/**
 * @function generateToken
 * @description Generates a JSON Web Token (JWT) for a given user ID.
 * @param {string} userId - The unique identifier of the user.
 * @returns {string} The generated JWT.
 * @security Uses a strong, secret key for signing to prevent tampering.
 * Sets an expiration time to limit the window of opportunity for stolen tokens.
 */
export const generateToken = (userId: string): string => {
  // Sign the JWT with the user ID as the payload.
  // Uses the JWT_SECRET for signing and JWT_EXPIRES_IN for token expiration.
  // The 'id' field in the payload is a common convention.
  return jwt.sign({ id: userId }, JWT_SECRET, {
    expiresIn: JWT_EXPIRES_IN, // Token expiration time (e.g., '1d', '8h')
  });
};

/**
 * @function verifyToken
 * @description Verifies a given JSON Web Token (JWT).
 * @param {string} token - The JWT string to verify.
 * @returns {string | object | null} The decoded payload if the token is valid, otherwise null.
 * @security Verifies the token's signature against the secret key and checks expiration.
 * Crucial for ensuring the authenticity and integrity of incoming tokens.
 */
export const verifyToken = (token: string): string | jwt.JwtPayload | null => {
  try {
    // Verify the token using the JWT_SECRET.
    // This will throw an error if the token is invalid (e.g., expired, malformed, wrong signature).
    const decoded = jwt.verify(token, JWT_SECRET);
    return decoded; // Return the decoded payload
  } catch (error) {
    // If verification fails, log the error (e.g., TokenExpiredError, JsonWebTokenError)
    console.error('JWT verification failed:', (error as Error).message);
    return null; // Return null to indicate invalid token
  }
};
