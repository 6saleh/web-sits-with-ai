// src/app.ts
import express from 'express'; // Import the Express framework
import helmet from 'helmet'; // Import Helmet for setting security-related HTTP headers
import cors from 'cors'; // Import CORS for handling Cross-Origin Resource Sharing
import xss from 'xss-clean'; // Import xss-clean for sanitizing user input against XSS attacks
import hpp from 'hpp'; // Import hpp for protecting against HTTP Parameter Pollution attacks
import rateLimit from 'express-rate-limit'; // Import express-rate-limit for rate limiting requests
import { StatusCodes } from 'http-status-codes'; // Import HTTP status codes for better readability
import { errorHandler } from './middleware/error.middleware'; // Import our custom error handling middleware
import authRoutes from './routes/auth.routes'; // Import authentication routes
import userRoutes from './routes/user.routes'; // Import user-related routes
import orderRoutes from './routes/order.routes'; // Import order-related routes

// Create an Express application instance
const app = express();

/**
 * @description Rate limiter configuration for all API requests.
 * Prevents brute-force attacks by limiting the number of requests from a single IP address.
 * @security Critical for preventing DoS and brute-force attacks.
 */
const apiLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes window
  max: 100, // Limit each IP to 100 requests per window
  message: 'Too many requests from this IP, please try again after 15 minutes.', // Error message
  standardHeaders: true, // Return rate limit info in the `RateLimit-*` headers
  legacyHeaders: false, // Disable the `X-RateLimit-*` headers
});

// --- Security Middleware ---

// Apply Helmet to set various HTTP headers for security.
// These headers help protect against common web vulnerabilities.
app.use(helmet());
console.log('Middleware: Helmet applied for security headers.');

// Enable CORS for all routes.
// In a production environment, you might want to configure this to
// allow requests only from specific origins (e.g., `origin: 'https://yourfrontend.com'`).
app.use(cors());
console.log('Middleware: CORS applied.');

// Apply xss-clean to sanitize user input from request body, query, and params.
// This helps prevent Cross-Site Scripting (XSS) attacks.
app.use(xss());
console.log('Middleware: XSS-clean applied for input sanitization.');

// Apply hpp to protect against HTTP Parameter Pollution attacks.
// This prevents attackers from sending multiple query parameters with the same name.
app.use(hpp());
console.log('Middleware: HPP applied for parameter pollution protection.');

// Apply the rate limiter to all requests.
// This helps mitigate brute-force and denial-of-service (DoS) attacks.
app.use(apiLimiter);
console.log('Middleware: Rate limiting applied.');


// --- Body Parsers ---

// Middleware to parse JSON bodies from incoming requests.
// Limits the payload size to prevent DoS attacks via large payloads.
app.use(express.json({ limit: '10kb' }));
console.log('Middleware: JSON body parser applied with 10kb limit.');

// Middleware to parse URL-encoded bodies. Extended: true allows for rich objects and arrays.
app.use(express.urlencoded({ extended: true }));
console.log('Middleware: URL-encoded body parser applied.');


// --- Routes ---

// Define API routes. All routes will be prefixed with `/api`.
// This structure organizes routes logically and keeps the main app.ts clean.
app.use('/api/auth', authRoutes); // Authentication routes
console.log('Routes: /api/auth loaded.');
app.use('/api/users', userRoutes); // User-related routes
console.log('Routes: /api/users loaded.');
app.use('/api/orders', orderRoutes); // Order-related routes
console.log('Routes: /api/orders loaded.');


// --- Error Handling ---

// Catch-all for undefined routes. If a request reaches here, it means no route handled it.
app.all('*', (req, res, next) => {
  // Create an error object for "Not Found" with the appropriate status code.
  const error = new Error(`Can't find ${req.originalUrl} on this server!`) as any;
  error.statusCode = StatusCodes.NOT_FOUND; // Set HTTP status code to 404
  error.status = 'fail'; // Custom status for error response
  next(error); // Pass the error to the next middleware (our error handling middleware)
});
console.log('Middleware: Catch-all for undefined routes applied.');

// Centralized error handling middleware.
// This should be the last middleware in the chain.
app.use(errorHandler);
console.log('Middleware: Global error handler applied.');

export default app; // Export the configured Express app instance
