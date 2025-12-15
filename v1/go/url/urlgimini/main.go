package main

import (
	"crypto/rand"
	"database/sql"
	"encoding/base64"
	"fmt"
	"log"
	"net/http"
	"os" // For JWT_SECRET environment variable
	"strconv" // For pagination
	"strings"
	"sync" // For rate limiting
	"time"

	"github.com/gin-gonic/gin"
	_ "github.com/mattn/go-sqlite3"
	"golang.org/x/crypto/bcrypt"
	"github.com/dgrijalva/jwt-go"
)

// JWT Secret Key - IMPORTANT: In production, this MUST be a strong, randomly generated key stored securely (e.g., environment variable)
var jwtSecret = []byte(os.Getenv("JWT_SECRET"))

type URLShortener struct {
	db *sql.DB
}

type URLRequest struct {
	URL string `json:"url" binding:"required"`
}

type URLResponse struct {
	ShortURL    string    `json:"short_url"`
	OriginalURL string    `json:"original_url"`
	ShortCode   string    `json:"short_code"`
	CreatedAt   time.Time `json:"created_at"`
	Clicks      int       `json:"clicks"`
}

// New structs for User Management
type User struct {
	ID       int    `json:"id"`
	Username string `json:"username"`
	Password string `json:"-"` // Don't expose password in JSON
	Role     string `json:"role"` // Added for future admin panel
}

type SignupRequest struct {
	Username string `json:"username" binding:"required"`
	Password string `json:"password" binding:"required"`
}

type LoginRequest struct {
	Username string `json:"username" binding:"required"`
	Password string `json:"password" binding:"required"`
}

// Claims for JWT
type Claims struct {
	UserID   int    `json:"user_id"`
	Username string `json:"username"`
	jwt.StandardClaims
}

// Password Reset Structs
type PasswordResetRequest struct {
	Email string `json:"email" binding:"required,email"` // Assuming username is email for simplicity
}

type ResetPasswordConfirmRequest struct {
	Token       string `json:"token" binding:"required"`
	NewPassword string `json:"new_password" binding:"required"`
}

// --- Rate Limiting ---
// Simple in-memory rate limiter (NOT for production with multiple instances, use Redis or similar)
type Limiter struct {
	mu      sync.Mutex
	clients map[string]*ClientLimiter
}

type ClientLimiter struct {
	requests int
	lastSeen time.Time
}

func NewLimiter() *Limiter {
	return &Limiter{
		clients: make(map[string]*ClientLimiter),
	}
}

func (l *Limiter) Allow(ip string, maxRequests int, window time.Duration) bool {
	l.mu.Lock()
	defer l.mu.Unlock()

	client, exists := l.clients[ip]
	if !exists || time.Since(client.lastSeen) > window {
		l.clients[ip] = &ClientLimiter{
			requests: 1,
			lastSeen: time.Now(),
		}
		return true
	}

	if client.requests >= maxRequests {
		return false
	}

	client.requests++
	return true
}

// Global rate limiters
var loginLimiter = NewLimiter()
var signupLimiter = NewLimiter()
var passwordResetLimiter = NewLimiter()

// Rate Limiting Middleware
func rateLimitMiddleware(limiter *Limiter, maxRequests int, window time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ip := c.ClientIP()
		if !limiter.Allow(ip, maxRequests, window) {
			c.JSON(http.StatusTooManyRequests, gin.H{"error": "Too many requests. Please try again later."})
			c.Abort()
			return
		}
		c.Next()
	}
}

// Initialize database
func (us *URLShortener) initDB() error {
	// Create users table
	usersQuery := `
	CREATE TABLE IF NOT EXISTS users (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		username TEXT UNIQUE NOT NULL,
		password TEXT NOT NULL,
		role TEXT DEFAULT 'user', -- New column for user role (e.g., 'user', 'admin')
		created_at DATETIME DEFAULT CURRENT_TIMESTAMP
	)`
	_, err := us.db.Exec(usersQuery)
	if err != nil {
		return fmt.Errorf("failed to create users table: %w", err)
	}

	// Create urls table with user_id
	urlsQuery := `
	CREATE TABLE IF NOT EXISTS urls (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		short_code TEXT UNIQUE NOT NULL,
		original_url TEXT NOT NULL,
		user_id INTEGER, -- New column to link to users
		created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
		clicks INTEGER DEFAULT 0,
		FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
	)`

	_, err = us.db.Exec(urlsQuery)
	if err != nil {
		return fmt.Errorf("failed to create urls table: %w", err)
	}

	// Create password reset tokens table
	resetTokensQuery := `
	CREATE TABLE IF NOT EXISTS password_reset_tokens (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		user_id INTEGER NOT NULL,
		token TEXT UNIQUE NOT NULL,
		expires_at DATETIME NOT NULL,
		FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
	)`
	_, err = us.db.Exec(resetTokensQuery)
	if err != nil {
		return fmt.Errorf("failed to create password_reset_tokens table: %w", err)
	}

	return nil
}

// Generate random short code
func generateShortCode() string {
	bytes := make([]byte, 6)
	rand.Read(bytes)

	// Use base64 encoding and clean it up
	encoded := base64.URLEncoding.EncodeToString(bytes)
	// Remove padding and take first 6 characters
	shortCode := strings.ReplaceAll(encoded, "=", "")
	if len(shortCode) > 6 {
		shortCode = shortCode[:6]
	}

	return shortCode
}

// Generate a secure, one-time use token for password reset
func generateResetToken() string {
	bytes := make([]byte, 32) // 32 bytes for a longer, more secure token
	rand.Read(bytes)
	return base64.URLEncoding.EncodeToString(bytes)
}

// Add URL validation
func isValidURL(url string) bool {
	return strings.HasPrefix(url, "http://") || strings.HasPrefix(url, "https://")
}

// Helper to get user ID from context
func getUserIDFromContext(c *gin.Context) (int, bool) {
	userID, exists := c.Get("user_id")
	if !exists {
		return 0, false
	}
	return userID.(int), true
}

// --- Authentication Handlers ---

// User Signup
func (us *URLShortener) signup(c *gin.Context) {
	var req SignupRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid request format. Username and password are required."})
		return
	}

	if len(req.Username) < 4 {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Username must be at least 4 characters long."})
		return
	}
	if len(req.Password) < 8 {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Password must be at least 8 characters long."})
		return
	}

	// Hash password
	hashedPassword, err := bcrypt.GenerateFromPassword([]byte(req.Password), bcrypt.DefaultCost)
	if err != nil {
		log.Printf("Error hashing password: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to process password."})
		return
	}

	// Insert user into database
	_, err = us.db.Exec(
		"INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
		req.Username, string(hashedPassword), "user", // Default role is 'user'
	)
	if err != nil {
		if strings.Contains(err.Error(), "UNIQUE constraint failed: users.username") {
			c.JSON(http.StatusConflict, gin.H{"error": "Username already exists. Please choose a different one."})
			return
		}
		log.Printf("Error creating user: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to register user."})
		return
	}

	c.JSON(http.StatusCreated, gin.H{"message": "User registered successfully"})
}

// User Login
func (us *URLShortener) login(c *gin.Context) {
	var req LoginRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid request format. Username and password are required."})
		return
	}

	var user User
	err := us.db.QueryRow("SELECT id, username, password, role FROM users WHERE username = ?", req.Username).Scan(&user.ID, &user.Username, &user.Password, &user.Role)
	if err != nil {
		if err == sql.ErrNoRows {
			c.JSON(http.StatusUnauthorized, gin.H{"error": "Invalid username or password."})
			return
		}
		log.Printf("Error querying user for login: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error during login."})
		return
	}

	// Compare password
	err = bcrypt.CompareHashAndPassword([]byte(user.Password), []byte(req.Password))
	if err != nil {
		c.JSON(http.StatusUnauthorized, gin.H{"error": "Invalid username or password."})
		return
	}

	// Generate JWT token
	expirationTime := time.Now().Add(24 * time.Hour) // Token valid for 24 hours
	claims := &Claims{
		UserID:   user.ID,
		Username: user.Username,
		StandardClaims: jwt.StandardClaims{
			ExpiresAt: expirationTime.Unix(),
		},
	}

	token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
	tokenString, err := token.SignedString(jwtSecret)
	if err != nil {
		log.Printf("Error signing JWT token: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to generate authentication token."})
		return
	}

	c.JSON(http.StatusOK, gin.H{"token": tokenString})
}

// JWT Authentication Middleware
func authMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		tokenString := c.GetHeader("Authorization")
		if tokenString == "" {
			c.JSON(http.StatusUnauthorized, gin.H{"error": "Authorization header required."})
			c.Abort()
			return
		}

		// Bearer token
		if !strings.HasPrefix(tokenString, "Bearer ") {
			c.JSON(http.StatusUnauthorized, gin.H{"error": "Invalid token format. Must be Bearer <token>."})
			c.Abort()
			return
		}
		tokenString = tokenString[len("Bearer "):]

		claims := &Claims{}
		token, err := jwt.ParseWithClaims(tokenString, claims, func(token *jwt.Token) (interface{}, error) {
			return jwtSecret, nil
		})

		if err != nil {
			if err == jwt.ErrSignatureInvalid {
				c.JSON(http.StatusUnauthorized, gin.H{"error": "Invalid token signature."})
				c.Abort()
				return
			}
			log.Printf("JWT parsing error: %v", err)
			c.JSON(http.StatusUnauthorized, gin.H{"error": "Authentication failed. Please log in again."})
			c.Abort()
			return
		}

		if !token.Valid {
			c.JSON(http.StatusUnauthorized, gin.H{"error": "Invalid or expired token. Please log in again."})
			c.Abort()
			return
		}

		c.Set("user_id", claims.UserID)
		c.Set("username", claims.Username)
		c.Next()
	}
}

// --- Password Reset Handlers ---

// Request password reset (sends an email conceptually)
func (us *URLShortener) requestPasswordReset(c *gin.Context) {
	var req PasswordResetRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid request format. A valid email is required."})
		return
	}

	var userID int
	var username string
	// Assuming username is used as email for simplicity. In a real app, add an email column to users table.
	err := us.db.QueryRow("SELECT id, username FROM users WHERE username = ?", req.Email).Scan(&userID, &username)
	if err != nil {
		if err == sql.ErrNoRows {
			// Don't reveal if user exists or not for security reasons
			log.Printf("Password reset request for non-existent user: %s", req.Email)
			c.JSON(http.StatusOK, gin.H{"message": "If an account with that username/email exists, a password reset link has been sent."})
			return
		}
		log.Printf("Database error during password reset request: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "An internal error occurred. Please try again."})
		return
	}

	// Generate token and store it
	token := generateResetToken()
	expiresAt := time.Now().Add(1 * time.Hour) // Token valid for 1 hour

	_, err = us.db.Exec("INSERT INTO password_reset_tokens (user_id, token, expires_at) VALUES (?, ?, ?)", userID, token, expiresAt)
	if err != nil {
		log.Printf("Error storing reset token: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to generate reset token. Please try again."})
		return
	}

	// --- CONCEPTUAL: SEND EMAIL HERE ---
	// In a real application, you would integrate with an email sending service (e.g., SendGrid, Mailgun, AWS SES).
	// The reset link would be sent to the user's registered email address.
	resetLink := fmt.Sprintf("http://localhost:8080/reset-password?token=%s", token)
	log.Printf("Password reset link for %s: %s (In production, this would be emailed to the user)", username, resetLink)
	// Example email sending (requires external library/service)
	// go sendEmail(req.Email, "Password Reset Request", fmt.Sprintf("Click here to reset your password: %s", resetLink))

	c.JSON(http.StatusOK, gin.H{"message": "If an account with that username/email exists, a password reset link has been sent."})
}

// Confirm password reset and set new password
func (us *URLShortener) confirmPasswordReset(c *gin.Context) {
	var req ResetPasswordConfirmRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid request format or missing token/new password."})
		return
	}

	if len(req.NewPassword) < 8 {
		c.JSON(http.StatusBadRequest, gin.H{"error": "New password must be at least 8 characters long."})
		return
	}

	var userID int
	var expiresAt time.Time
	err := us.db.QueryRow("SELECT user_id, expires_at FROM password_reset_tokens WHERE token = ?", req.Token).Scan(&userID, &expiresAt)
	if err != nil {
		if err == sql.ErrNoRows {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid or expired reset token."})
			return
		}
		log.Printf("Database error during password reset confirmation: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "An internal error occurred. Please try again."})
		return
	}

	if time.Now().After(expiresAt) {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Reset token has expired. Please request a new one."})
		// Delete expired token for cleanup
		us.db.Exec("DELETE FROM password_reset_tokens WHERE token = ?", req.Token)
		return
	}

	// Hash the new password
	hashedPassword, err := bcrypt.GenerateFromPassword([]byte(req.NewPassword), bcrypt.DefaultCost)
	if err != nil {
		log.Printf("Error hashing new password for reset: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to process new password."})
		return
	}

	// Update user's password in a transaction to ensure atomicity
	tx, err := us.db.Begin()
	if err != nil {
		log.Printf("Error starting transaction for password reset: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to reset password."})
		return
	}
	defer tx.Rollback() // Rollback if not committed

	_, err = tx.Exec("UPDATE users SET password = ? WHERE id = ?", string(hashedPassword), userID)
	if err != nil {
		log.Printf("Error updating password: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to update password."})
		return
	}

	// Invalidate the token after use
	_, err = tx.Exec("DELETE FROM password_reset_tokens WHERE token = ?", req.Token)
	if err != nil {
		log.Printf("Failed to delete used reset token: %v", err)
		// This is not critical to user success, but good for cleanup
	}

	if err := tx.Commit(); err != nil {
		log.Printf("Error committing transaction for password reset: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to finalize password reset."})
		return
	}

	c.JSON(http.StatusOK, gin.H{"message": "Password has been reset successfully. You can now log in."})
}

// --- URL Shortener Handlers (Modified for user_id and Dashboard features) ---

// Create short URL (now requires authentication and assigns to user)
func (us *URLShortener) createShortURL(c *gin.Context) {
	userID, exists := getUserIDFromContext(c)
	if !exists {
		c.JSON(http.StatusUnauthorized, gin.H{"error": "User not authenticated."})
		return
	}

	var req URLRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid request format. URL is required."})
		return
	}

	// Validate URL
	if !isValidURL(req.URL) {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid URL format. Must start with http:// or https://."})
		return
	}

	// Generate unique short code
	var shortCode string
	for {
		shortCode = generateShortCode()

		// Check if short code already exists
		var exists bool
		err := us.db.QueryRow("SELECT EXISTS(SELECT 1 FROM urls WHERE short_code = ?)", shortCode).Scan(&exists)
		if err != nil {
			log.Printf("Database error checking short code existence: %v", err)
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error checking short code."})
			return
		}

		if !exists {
			break
		}
	}

	// Insert into database with user_id
	_, err := us.db.Exec(
		"INSERT INTO urls (short_code, original_url, user_id) VALUES (?, ?, ?)",
		shortCode, req.URL, userID,
	)
	if err != nil {
		log.Printf("Error inserting new URL: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create short URL."})
		return
	}

	// Return response
	response := URLResponse{
		ShortURL:    "http://localhost:8080/" + shortCode, // Use actual domain in production
		OriginalURL: req.URL,
		ShortCode:   shortCode,
		CreatedAt:   time.Now(),
		Clicks:      0,
	}

	c.JSON(http.StatusCreated, response)
}

// Redirect to original URL (no auth required)
func (us *URLShortener) redirectURL(c *gin.Context) {
	shortCode := c.Param("code")

	// Get original URL and increment clicks
	var originalURL string
	err := us.db.QueryRow("SELECT original_url FROM urls WHERE short_code = ?", shortCode).Scan(&originalURL)
	if err != nil {
		if err == sql.ErrNoRows {
			c.JSON(http.StatusNotFound, gin.H{"error": "Short URL not found."})
			return
		}
		log.Printf("Database error during URL redirection: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error during redirection."})
		return
	}

	// Increment click count (fire and forget, don't block redirect)
	go func() {
		_, err := us.db.Exec("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", shortCode)
		if err != nil {
			log.Printf("Failed to increment clicks for %s: %v", shortCode, err)
		}
	}()

	// Redirect to original URL
	c.Redirect(http.StatusMovedPermanently, originalURL)
}

// Get URL statistics (no auth required for public stats)
func (us *URLShortener) getURLStats(c *gin.Context) {
	shortCode := c.Param("code")

	var response URLResponse
	err := us.db.QueryRow(
		"SELECT short_code, original_url, created_at, clicks FROM urls WHERE short_code = ?",
		shortCode,
	).Scan(&response.ShortCode, &response.OriginalURL, &response.CreatedAt, &response.Clicks)

	if err != nil {
		if err == sql.ErrNoRows {
			c.JSON(http.StatusNotFound, gin.H{"error": "Short URL not found."})
			return
		}
		log.Printf("Database error fetching URL stats: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error fetching statistics."})
		return
	}

	response.ShortURL = "http://localhost:8080/" + response.ShortCode // Use actual domain in production
	c.JSON(http.StatusOK, response)
}

// List all URLs for the authenticated user with pagination, search, and sort
func (us *URLShortener) listUserURLs(c *gin.Context) {
	userID, exists := getUserIDFromContext(c)
	if !exists {
		c.JSON(http.StatusUnauthorized, gin.H{"error": "User not authenticated."})
		return
	}

	// Pagination
	pageStr := c.DefaultQuery("page", "1")
	limitStr := c.DefaultQuery("limit", "10")
	page, err := strconv.Atoi(pageStr)
	if err != nil || page < 1 {
		page = 1
	}
	limit, err := strconv.Atoi(limitStr)
	if err != nil || limit < 1 || limit > 100 { // Max 100 items per page
		limit = 10
	}
	offset := (page - 1) * limit

	// Search
	search := c.DefaultQuery("search", "")
	searchClause := ""
	queryArgs := []interface{}{userID} // Start with userID
	if search != "" {
		searchClause = " AND (original_url LIKE ? OR short_code LIKE ?)"
		queryArgs = append(queryArgs, "%"+search+"%", "%"+search+"%")
	}

	// Sorting
	sortBy := c.DefaultQuery("sort_by", "created_at")
	sortOrder := c.DefaultQuery("sort_order", "DESC")
	if !isValidSortColumn(sortBy) {
		sortBy = "created_at"
	}
	if !isValidSortOrder(sortOrder) {
		sortOrder = "DESC"
	}

	// Count total URLs for pagination metadata
	countQuery := fmt.Sprintf("SELECT COUNT(*) FROM urls WHERE user_id = ? %s", searchClause)
	var totalCount int
	countArgs := []interface{}{userID}
	if search != "" {
		countArgs = append(countArgs, "%"+search+"%", "%"+search+"%")
	}
	err = us.db.QueryRow(countQuery, countArgs...).Scan(&totalCount)
	if err != nil {
		log.Printf("Database error counting URLs: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error fetching URL count."})
		return
	}

	query := fmt.Sprintf("SELECT short_code, original_url, created_at, clicks FROM urls WHERE user_id = ? %s ORDER BY %s %s LIMIT ? OFFSET ?",
		searchClause, sortBy, sortOrder)

	queryArgs = append(queryArgs, limit, offset)

	rows, err := us.db.Query(query, queryArgs...)
	if err != nil {
		log.Printf("Database error querying user URLs: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error fetching URLs."})
		return
	}
	defer rows.Close()

	var urls []URLResponse
	for rows.Next() {
		var url URLResponse
		err := rows.Scan(&url.ShortCode, &url.OriginalURL, &url.CreatedAt, &url.Clicks)
		if err != nil {
			log.Printf("Error scanning URL row: %v", err)
			continue // Skip malformed rows
		}
		url.ShortURL = "http://localhost:8080/" + url.ShortCode // Use actual domain in production
		urls = append(urls, url)
	}

	c.JSON(http.StatusOK, gin.H{
		"urls":        urls,
		"total_count": totalCount,
		"page":        page,
		"limit":       limit,
		"total_pages": (totalCount + limit - 1) / limit, // Ceiling division
	})
}

// Helper functions for sorting
func isValidSortColumn(col string) bool {
	validCols := map[string]bool{
		"created_at":   true,
		"clicks":       true,
		"original_url": true,
		"short_code":   true,
	}
	return validCols[col]
}

func isValidSortOrder(order string) bool {
	return order == "ASC" || order == "DESC"
}

// Delete a URL for the authenticated user
func (us *URLShortener) deleteURL(c *gin.Context) {
	userID, exists := getUserIDFromContext(c)
	if !exists {
		c.JSON(http.StatusUnauthorized, gin.H{"error": "User not authenticated."})
		return
	}

	shortCode := c.Param("code")

	result, err := us.db.Exec("DELETE FROM urls WHERE short_code = ? AND user_id = ?", shortCode, userID)
	if err != nil {
		log.Printf("Error deleting URL: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to delete URL."})
		return
	}

	rowsAffected, err := result.RowsAffected()
	if err != nil {
		log.Printf("Error checking rows affected after delete: %v", err)
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to confirm URL deletion."})
		return
	}

	if rowsAffected == 0 {
		c.JSON(http.StatusNotFound, gin.H{"error": "URL not found or not owned by user."})
		return
	}

	c.JSON(http.StatusOK, gin.H{"message": "URL deleted successfully."})
}

// Health check
func (us *URLShortener) healthCheck(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{
		"status": "healthy",
		"time":   time.Now(),
	})
}

func main() {
	// Check for JWT_SECRET environment variable
	if os.Getenv("JWT_SECRET") == "" {
		log.Fatal("JWT_SECRET environment variable not set. Please set a strong, random secret key.")
	}

	// Initialize database
	db, err := sql.Open("sqlite3", "./urls.db")
	if err != nil {
		log.Fatal("Failed to open database:", err)
	}
	defer db.Close()

	urlShortener := &URLShortener{db: db}

	// Initialize database schema
	if err := urlShortener.initDB(); err != nil {
		log.Fatal("Failed to initialize database:", err)
	}

	// Initialize Gin router
	r := gin.Default()

	// Load HTML templates
	r.LoadHTMLGlob("templates/*.html")

	// Serve static files (CSS, JS, etc.)
	r.Static("/static", "./static")

	// Add CORS middleware (consider stricter origins in production)
	r.Use(func(c *gin.Context) {
		c.Header("Access-Control-Allow-Origin", "*") // For development, consider specific origins in production
		c.Header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
		c.Header("Access-Control-Allow-Headers", "Content-Type, Authorization")
		c.Header("Access-Control-Allow-Credentials", "true")

		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(204)
			return
		}

		c.Next()
	})

	// --- Public Routes ---
	r.GET("/health", urlShortener.healthCheck)
	r.GET("/stats/:code", urlShortener.getURLStats)
	r.GET("/:code", urlShortener.redirectURL) // Short URL redirection

	// --- Authentication API Routes (with rate limiting) ---
	r.POST("/api/signup", rateLimitMiddleware(signupLimiter, 5, 1*time.Minute), urlShortener.signup)
	r.POST("/api/login", rateLimitMiddleware(loginLimiter, 10, 1*time.Minute), urlShortener.login)

	// --- Password Reset API Routes (with rate limiting) ---
	r.POST("/api/request-password-reset", rateLimitMiddleware(passwordResetLimiter, 3, 5*time.Minute), urlShortener.requestPasswordReset)
	r.POST("/api/confirm-password-reset", urlShortener.confirmPasswordReset)

	// --- Template Routes ---
	r.GET("/signup", func(c *gin.Context) {
		c.HTML(http.StatusOK, "signup.html", nil)
	})
	r.GET("/login", func(c *gin.Context) {
		c.HTML(http.StatusOK, "login.html", nil)
	})
	r.GET("/forgot-password", func(c *gin.Context) {
		c.HTML(http.StatusOK, "forgot_password.html", nil)
	})
	r.GET("/reset-password", func(c *gin.Context) {
		// Pass the token from query param to the template so JS can read it
		c.HTML(http.StatusOK, "reset_password.html", gin.H{"token": c.Query("token")})
	})

	// --- Authenticated API Routes ---
	authenticated := r.Group("/api")
	authenticated.Use(authMiddleware()) // Protect all routes in this group
	{
		authenticated.POST("/shorten", urlShortener.createShortURL)
		authenticated.GET("/user/urls", urlShortener.listUserURLs)
		authenticated.DELETE("/urls/:code", urlShortener.deleteURL)
	}

	// --- Dashboard Route (requires authentication) ---
	r.GET("/dashboard", authMiddleware(), func(c *gin.Context) {
		username, _ := c.Get("username") // Get username from context set by authMiddleware
		c.HTML(http.StatusOK, "dashboard.html", gin.H{"username": username})
	})

	// Start server
	log.Println("URL Shortener starting on :8080")
	log.Println("\nAPI Endpoints:")
	log.Println("  POST /api/signup (Rate Limited) - Register a new user")
	log.Println("  POST /api/login (Rate Limited) - Authenticate user and get JWT")
	log.Println("  POST /api/request-password-reset (Rate Limited) - Request password reset link")
	log.Println("  POST /api/confirm-password-reset - Confirm password reset with token")
	log.Println("  POST /api/shorten (Auth Required) - Create short URL for authenticated user")
	log.Println("  GET  /api/user/urls (Auth Required) - List URLs for authenticated user (with pagination, search, sort)")
	log.Println("  DELETE /api/urls/:code (Auth Required) - Delete a URL for authenticated user")
	log.Println("  GET  /stats/:code - Get public URL statistics")
	log.Println("  GET  /:code - Redirect to original URL")
	log.Println("  GET  /health - Health check")

	log.Println("\nWeb Pages:")
	log.Println("  GET  /signup - Signup page")
	log.Println("  GET  /login - Login page")
	log.Println("  GET  /forgot-password - Forgot password request page")
	log.Println("  GET  /reset-password?token=... - Password reset confirmation page")
	log.Println("  GET  /dashboard (Auth Required) - User dashboard")

	if err := r.Run(":8080"); err != nil {
		log.Fatal("Failed to start server:", err)
	}
}

