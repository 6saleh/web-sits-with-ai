package main

import (
	"crypto/rand"
	"database/sql"
	"encoding/base64"
	"fmt"
	"log"
	"net/http"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/gin-contrib/sessions"
	"github.com/gin-contrib/sessions/cookie"
	_ "github.com/mattn/go-sqlite3"
	"golang.org/x/crypto/bcrypt" // For password hashing
)

// --- Existing URL Shortener Structs and Functions (unchanged, just added here for context) ---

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

// Initialize database
func (us *URLShortener) initDB() error {
	query := `
	CREATE TABLE IF NOT EXISTS urls (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		short_code TEXT UNIQUE NOT NULL,
		original_url TEXT NOT NULL,
		created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
		clicks INTEGER DEFAULT 0
	)`

	_, err := us.db.Exec(query)
	if err != nil {
		return err
	}

	// Add users table
	userQuery := `
	CREATE TABLE IF NOT EXISTS users (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		username TEXT UNIQUE NOT NULL,
		password_hash TEXT NOT NULL,
		created_at DATETIME DEFAULT CURRENT_TIMESTAMP
	)`
	_, err = us.db.Exec(userQuery)
	return err
}

// Generate random short code
func generateShortCode() string {
	bytes := make([]byte, 6)
	rand.Read(bytes)

	encoded := base64.URLEncoding.EncodeToString(bytes)
	shortCode := strings.ReplaceAll(encoded, "=", "")
	if len(shortCode) > 6 {
		shortCode = shortCode[:6]
	}

	return shortCode
}

// Add URL validation
func isValidURL(url string) bool {
	return strings.HasPrefix(url, "http://") || strings.HasPrefix(url, "https://")
}

// Create short URL (modified slightly to be an API endpoint only, not dashboard integrated yet)
func (us *URLShortener) createShortURL(c *gin.Context) {
	var req URLRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid request format"})
		return
	}

	if !isValidURL(req.URL) {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid URL format. Must start with http:// or https://"})
		return
	}

	var shortCode string
	for {
		shortCode = generateShortCode()
		var exists bool
		err := us.db.QueryRow("SELECT EXISTS(SELECT 1 FROM urls WHERE short_code = ?)", shortCode).Scan(&exists)
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			return
		}
		if !exists {
			break
		}
	}

	_, err := us.db.Exec(
		"INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
		shortCode, req.URL,
	)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create short URL"})
		return
	}

	response := URLResponse{
		ShortURL:    "http://localhost:8080/" + shortCode,
		OriginalURL: req.URL,
		ShortCode:   shortCode,
		CreatedAt:   time.Now(),
		Clicks:      0,
	}

	c.JSON(http.StatusCreated, response)
}

// Redirect to original URL
func (us *URLShortener) redirectURL(c *gin.Context) {
	shortCode := c.Param("code")

	var originalURL string
	err := us.db.QueryRow("SELECT original_url FROM urls WHERE short_code = ?", shortCode).Scan(&originalURL)
	if err != nil {
		if err == sql.ErrNoRows {
			c.JSON(http.StatusNotFound, gin.H{"error": "Short URL not found"})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
		return
	}

	_, err = us.db.Exec("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", shortCode)
	if err != nil {
		log.Printf("Failed to increment clicks: %v", err)
	}

	c.Redirect(http.StatusMovedPermanently, originalURL)
}

// Get URL statistics
func (us *URLShortener) getURLStats(c *gin.Context) {
	shortCode := c.Param("code")

	var response URLResponse
	err := us.db.QueryRow(
		"SELECT short_code, original_url, created_at, clicks FROM urls WHERE short_code = ?",
		shortCode,
	).Scan(&response.ShortCode, &response.OriginalURL, &response.CreatedAt, &response.Clicks)

	if err != nil {
		if err == sql.ErrNoRows {
			c.JSON(http.StatusNotFound, gin.H{"error": "Short URL not found"})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
		return
	}

	response.ShortURL = "http://localhost:8080/" + response.ShortCode
	c.JSON(http.StatusOK, response)
}

// List all URLs (consider making this user-specific for dashboard)
func (us *URLShortener) listURLs(c *gin.Context) {
	rows, err := us.db.Query("SELECT short_code, original_url, created_at, clicks FROM urls ORDER BY created_at DESC")
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
		return
	}
	defer rows.Close()

	var urls []URLResponse
	for rows.Next() {
		var url URLResponse
		err := rows.Scan(&url.ShortCode, &url.OriginalURL, &url.CreatedAt, &url.Clicks)
		if err != nil {
			continue
		}
		url.ShortURL = "http://localhost:8080/" + url.ShortCode
		urls = append(urls, url)
	}

	c.JSON(http.StatusOK, gin.H{"urls": urls, "count": len(urls)})
}

// Health check
func (us *URLShortener) healthCheck(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{
		"status": "healthy",
		"time":   time.Now(),
	})
}

// --- New User Management and Dashboard Logic ---

type User struct {
	ID           int64
	Username     string
	PasswordHash string
	CreatedAt    time.Time
}

type Credentials struct {
	Username string `form:"username" binding:"required"`
	Password string `form:"password" binding:"required"`
}

const userKey = "user_id" // Key for storing user ID in session

// Middleware to check if user is authenticated
func authRequired() gin.HandlerFunc {
	return func(c *gin.Context) {
		session := sessions.Default(c)
		userID := session.Get(userKey)
		if userID == nil {
			// User not logged in, redirect to login page
			c.Redirect(http.StatusFound, "/login")
			c.Abort()
			return
		}
		c.Next()
	}
}

// Render signup page
func (us *URLShortener) showSignupPage(c *gin.Context) {
	c.HTML(http.StatusOK, "signup.html", nil)
}

// Handle signup form submission
func (us *URLShortener) signupUser(c *gin.Context) {
	var creds Credentials
	if err := c.ShouldBind(&creds); err != nil {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{"error": "Invalid username or password format"})
		return
	}

	// Hash the password
	hashedPassword, err := bcrypt.GenerateFromPassword([]byte(creds.Password), bcrypt.DefaultCost)
	if err != nil {
		log.Printf("Error hashing password: %v", err)
		c.HTML(http.StatusInternalServerError, "signup.html", gin.H{"error": "Failed to create user"})
		return
	}

	// Insert user into database
	_, err = us.db.Exec(
		"INSERT INTO users (username, password_hash) VALUES (?, ?)",
		creds.Username, string(hashedPassword),
	)
	if err != nil {
		// Check for unique constraint violation
		if strings.Contains(err.Error(), "UNIQUE constraint failed") {
			c.HTML(http.StatusConflict, "signup.html", gin.H{"error": "Username already exists"})
			return
		}
		log.Printf("Error inserting user: %v", err)
		c.HTML(http.StatusInternalServerError, "signup.html", gin.H{"error": "Failed to create user"})
		return
	}

	// Redirect to login page after successful signup
	c.Redirect(http.StatusFound, "/login")
}

// Render login page
func (us *URLShortener) showLoginPage(c *gin.Context) {
	session := sessions.Default(c)
	if session.Get(userKey) != nil {
		// Already logged in, redirect to dashboard
		c.Redirect(http.StatusFound, "/dashboard")
		return
	}
	c.HTML(http.StatusOK, "login.html", nil)
}

// Handle login form submission
func (us *URLShortener) loginUser(c *gin.Context) {
	var creds Credentials
	if err := c.ShouldBind(&creds); err != nil {
		c.HTML(http.StatusBadRequest, "login.html", gin.H{"error": "Please provide username and password"})
		return
	}

	// Retrieve user from database
	var user User
	err := us.db.QueryRow(
		"SELECT id, username, password_hash FROM users WHERE username = ?",
		creds.Username,
	).Scan(&user.ID, &user.Username, &user.PasswordHash)

	if err != nil {
		if err == sql.ErrNoRows {
			c.HTML(http.StatusUnauthorized, "login.html", gin.H{"error": "Invalid username or password"})
			return
		}
		log.Printf("Database error during login: %v", err)
		c.HTML(http.StatusInternalServerError, "login.html", gin.H{"error": "An error occurred"})
		return
	}

	// Compare provided password with hashed password
	err = bcrypt.CompareHashAndPassword([]byte(user.PasswordHash), []byte(creds.Password))
	if err != nil {
		c.HTML(http.StatusUnauthorized, "login.html", gin.H{"error": "Invalid username or password"})
		return
	}

	// Set session
	session := sessions.Default(c)
	session.Set(userKey, user.ID)
	if err := session.Save(); err != nil {
		log.Printf("Error saving session: %v", err)
		c.HTML(http.StatusInternalServerError, "login.html", gin.H{"error": "Login failed"})
		return
	}

	c.Redirect(http.StatusFound, "/dashboard")
}

// Handle logout
func (us *URLShortener) logoutUser(c *gin.Context) {
	session := sessions.Default(c)
	session.Delete(userKey)
	if err := session.Save(); err != nil {
		log.Printf("Error saving session after logout: %v", err)
	}
	c.Redirect(http.StatusFound, "/login")
}

// Show dashboard (protected)
func (us *URLShortener) showDashboard(c *gin.Context) {
	session := sessions.Default(c)
	userID := session.Get(userKey).(int64) // Type assert to int64
	fmt.Println(userID)

	// Fetch user's URLs for the dashboard (simplified, you'd filter by user_id)
	rows, err := us.db.Query("SELECT short_code, original_url, created_at, clicks FROM urls ORDER BY created_at DESC")
	if err != nil {
		log.Printf("Error fetching URLs for dashboard: %v", err)
		c.HTML(http.StatusInternalServerError, "dashboard.html", gin.H{"error": "Failed to load URLs"})
		return
	}
	defer rows.Close()

	var userURLs []URLResponse
	for rows.Next() {
		var url URLResponse
		err := rows.Scan(&url.ShortCode, &url.OriginalURL, &url.CreatedAt, &url.Clicks)
		if err != nil {
			log.Printf("Error scanning URL row: %v", err)
			continue
		}
		url.ShortURL = "http://localhost:8080/" + url.ShortCode
		userURLs = append(userURLs, url)
	}

	// In a real app, you'd fetch the username from the DB based on userID
	// For simplicity, let's just pass a generic "User" or fetch it if needed.
	c.HTML(http.StatusOK, "dashboard.html", gin.H{
		"username": "Dashboard User", // Replace with actual username from DB
		"urls": userURLs,
	})
}


func main() {
	db, err := sql.Open("sqlite3", "./urls.db")
	if err != nil {
		log.Fatal("Failed to open database:", err)
	}
	defer db.Close()

	urlShortener := &URLShortener{db: db}

	if err := urlShortener.initDB(); err != nil {
		log.Fatal("Failed to initialize database:", err)
	}

	r := gin.Default()

	// Load HTML templates
	r.LoadHTMLGlob("templates/*")

	// Serve static files (CSS, JS)
	r.Static("/static", "./static")

	// Session middleware
	store := cookie.NewStore([]byte("super-secret-key")) // Change this key in production!
	r.Use(sessions.Sessions("mysession", store))

	// Add CORS middleware (if your API is consumed by a separate frontend app, keep this)
	r.Use(func(c *gin.Context) {
		c.Header("Access-Control-Allow-Origin", "*")
		c.Header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
		c.Header("Access-Control-Allow-Headers", "Content-Type")

		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(204)
			return
		}
		c.Next()
	})

	// Public API Endpoints (from original design)
	r.GET("/health", urlShortener.healthCheck)
	r.POST("/shorten", urlShortener.createShortURL) // This is now an API endpoint for shortens
	r.GET("/urls", urlShortener.listURLs)           // This is an API endpoint for listing
	r.GET("/stats/:code", urlShortener.getURLStats)
	r.GET("/:code", urlShortener.redirectURL)

	// User Authentication Routes (Frontend-facing)
	r.GET("/signup", urlShortener.showSignupPage)
	r.POST("/signup", urlShortener.signupUser)
	r.GET("/login", urlShortener.showLoginPage)
	r.POST("/login", urlShortener.loginUser)
	r.GET("/logout", urlShortener.logoutUser)

	// Protected Dashboard Routes
	protected := r.Group("/dashboard")
	protected.Use(authRequired())
	{
		protected.GET("/", urlShortener.showDashboard)
		// Add more dashboard-specific routes here, e.g., to create/manage URLs for the logged-in user
		// protected.POST("/create-url", urlShortener.createURLForUser)
		// protected.GET("/my-urls", urlShortener.listUserURLs)
	}


	log.Println("URL Shortener with Dashboard starting on :8080")
	log.Println("API Endpoints:")
	log.Println("  POST /shorten - Create short URL (API)")
	log.Println("  GET  /urls - List all URLs (API)")
	log.Println("  GET  /stats/:code - Get URL statistics (API)")
	log.Println("  GET  /:code - Redirect to original URL (Public)")
	log.Println("  GET  /health - Health check (Public)")
	log.Println("Web Interface:")
	log.Println("  GET  /signup - Signup page")
	log.Println("  POST /signup - Register new user")
	log.Println("  GET  /login - Login page")
	log.Println("  POST /login - Authenticate user")
	log.Println("  GET  /logout - Logout user")
	log.Println("  GET  /dashboard - User Dashboard (Protected)")

	if err := r.Run(":8080"); err != nil {
		log.Fatal("Failed to start server:", err)
	}
}
