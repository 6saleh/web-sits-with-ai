package main

import (
	"crypto/rand"
	"database/sql"
	"encoding/base64"
	"log"
	"net/http"
	"strings"
	"time"

	"github.com/gin-contrib/sessions"
	"github.com/gin-contrib/sessions/cookie"
	"github.com/gin-gonic/gin"
	"golang.org/x/crypto/bcrypt"
	_ "github.com/mattn/go-sqlite3"
)

type URLShortener struct {
	db *sql.DB
}

type User struct {
	ID        int       `json:"id"`
	Username  string    `json:"username" binding:"required"`
	Email     string    `json:"email" binding:"required"`
	Password  string    `json:"password" binding:"required"`
	CreatedAt time.Time `json:"created_at"`
}

type URLRequest struct {
	URL string `json:"url" binding:"required"`
}

type URLResponse struct {
	ID          int       `json:"id"`
	ShortURL    string    `json:"short_url"`
	OriginalURL string    `json:"original_url"`
	ShortCode   string    `json:"short_code"`
	CreatedAt   time.Time `json:"created_at"`
	Clicks      int       `json:"clicks"`
	UserID      int       `json:"user_id,omitempty"`
}

// Initialize database
func (us *URLShortener) initDB() error {
	queries := []string{
		`CREATE TABLE IF NOT EXISTS users (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			username TEXT UNIQUE NOT NULL,
			email TEXT UNIQUE NOT NULL,
			password TEXT NOT NULL,
			created_at DATETIME DEFAULT CURRENT_TIMESTAMP
		)`,
		`CREATE TABLE IF NOT EXISTS urls (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			short_code TEXT UNIQUE NOT NULL,
			original_url TEXT NOT NULL,
			created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
			clicks INTEGER DEFAULT 0,
			user_id INTEGER,
			FOREIGN KEY(user_id) REFERENCES users(id)
		)`,
	}

	for _, query := range queries {
		_, err := us.db.Exec(query)
		if err != nil {
			return err
		}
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

// Add URL validation
func isValidURL(url string) bool {
	return strings.HasPrefix(url, "http://") || strings.HasPrefix(url, "https://")
}

// Hash password
func hashPassword(password string) (string, error) {
	bytes, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	return string(bytes), err
}

// Check password
func checkPasswordHash(password, hash string) bool {
	err := bcrypt.CompareHashAndPassword([]byte(hash), []byte(password))
	return err == nil
}

// Auth middleware
func (us *URLShortener) authRequired(c *gin.Context) {
	session := sessions.Default(c)
	userID := session.Get("user_id")
	if userID == nil {
		c.Redirect(http.StatusFound, "/login")
		c.Abort()
		return
	}
	c.Next()
}

// Get current user
func (us *URLShortener) getCurrentUser(c *gin.Context) *User {
	session := sessions.Default(c)
	userID := session.Get("user_id")
	if userID == nil {
		return nil
	}

	var user User
	err := us.db.QueryRow("SELECT id, username, email, created_at FROM users WHERE id = ?", userID).Scan(
		&user.ID, &user.Username, &user.Email, &user.CreatedAt,
	)
	if err != nil {
		return nil
	}
	return &user
}

// Render HTML templates
func (us *URLShortener) renderTemplate(c *gin.Context, name string, data gin.H) {
	user := us.getCurrentUser(c)
	if user != nil {
		data["user"] = user
	}
	c.HTML(http.StatusOK, name, data)
}

// Signup page
func (us *URLShortener) showSignup(c *gin.Context) {
	us.renderTemplate(c, "signup.html", gin.H{})
}

// Login page
func (us *URLShortener) showLogin(c *gin.Context) {
	us.renderTemplate(c, "login.html", gin.H{})
}

// Dashboard page
func (us *URLShortener) showDashboard(c *gin.Context) {
	user := us.getCurrentUser(c)
	if user == nil {
		c.Redirect(http.StatusFound, "/login")
		return
	}

	rows, err := us.db.Query("SELECT id, short_code, original_url, created_at, clicks FROM urls WHERE user_id = ? ORDER BY created_at DESC", user.ID)
	if err != nil {
		c.HTML(http.StatusInternalServerError, "dashboard.html", gin.H{"error": "Database error"})
		return
	}
	defer rows.Close()

	var urls []URLResponse
	for rows.Next() {
		var url URLResponse
		err := rows.Scan(&url.ID, &url.ShortCode, &url.OriginalURL, &url.CreatedAt, &url.Clicks)
		if err != nil {
			continue
		}
		url.ShortURL = "http://localhost:8080/" + url.ShortCode
		urls = append(urls, url)
	}

	us.renderTemplate(c, "dashboard.html", gin.H{"urls": urls})
}

// Process signup
func (us *URLShortener) processSignup(c *gin.Context) {
	var user User
	if err := c.ShouldBind(&user); err != nil {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{"error": "Invalid form data"})
		return
	}

	if len(user.Username) < 3 {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{"error": "Username must be at least 3 characters"})
		return
	}

	if len(user.Password) < 6 {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{"error": "Password must be at least 6 characters"})
		return
	}

	hashedPassword, err := hashPassword(user.Password)
	if err != nil {
		c.HTML(http.StatusInternalServerError, "signup.html", gin.H{"error": "Failed to create account"})
		return
	}

	_, err = us.db.Exec(
		"INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
		user.Username, user.Email, hashedPassword,
	)
	if err != nil {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{"error": "Username or email already exists"})
		return
	}

	c.Redirect(http.StatusFound, "/login")
}

// Process login
func (us *URLShortener) processLogin(c *gin.Context) {
	username := c.PostForm("username")
	password := c.PostForm("password")

	var user User
	err := us.db.QueryRow("SELECT id, username, password FROM users WHERE username = ?", username).Scan(
		&user.ID, &user.Username, &user.Password,
	)
	if err != nil {
		c.HTML(http.StatusUnauthorized, "login.html", gin.H{"error": "Invalid username or password"})
		return
	}

	if !checkPasswordHash(password, user.Password) {
		c.HTML(http.StatusUnauthorized, "login.html", gin.H{"error": "Invalid username or password"})
		return
	}

	session := sessions.Default(c)
	session.Set("user_id", user.ID)
	session.Save()

	c.Redirect(http.StatusFound, "/dashboard")
}

// Process logout
func (us *URLShortener) processLogout(c *gin.Context) {
	session := sessions.Default(c)
	session.Clear()
	session.Save()
	c.Redirect(http.StatusFound, "/login")
}

// Create short URL
func (us *URLShortener) createShortURL(c *gin.Context) {
	var req URLRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid request format"})
		return
	}

	// Validate URL
	if !isValidURL(req.URL) {
		c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid URL format. Must start with http:// or https://"})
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
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			return
		}
		
		if !exists {
			break
		}
	}

	// Get user ID if logged in
	user := us.getCurrentUser(c)
	var userID interface{}
	if user != nil {
		userID = user.ID
	} else {
		userID = nil
	}

	// Insert into database
	result, err := us.db.Exec(
		"INSERT INTO urls (short_code, original_url, user_id) VALUES (?, ?, ?)",
		shortCode, req.URL, userID,
	)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create short URL"})
		return
	}

	id, _ := result.LastInsertId()

	// Return response
	response := URLResponse{
		ID:          int(id),
		ShortURL:    "http://localhost:8080/" + shortCode,
		OriginalURL: req.URL,
		ShortCode:   shortCode,
		CreatedAt:   time.Now(),
		Clicks:      0,
	}

	if user != nil {
		response.UserID = user.ID
	}

	c.JSON(http.StatusCreated, response)
}

// Redirect to original URL
func (us *URLShortener) redirectURL(c *gin.Context) {
	shortCode := c.Param("code")
	
	// Get original URL and increment clicks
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

	// Increment click count
	_, err = us.db.Exec("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", shortCode)
	if err != nil {
		log.Printf("Failed to increment clicks: %v", err)
	}

	// Redirect to original URL
	c.Redirect(http.StatusMovedPermanently, originalURL)
}

// Get URL statistics
func (us *URLShortener) getURLStats(c *gin.Context) {
	shortCode := c.Param("code")
	
	var response URLResponse
	err := us.db.QueryRow(
		"SELECT id, short_code, original_url, created_at, clicks, user_id FROM urls WHERE short_code = ?",
		shortCode,
	).Scan(&response.ID, &response.ShortCode, &response.OriginalURL, &response.CreatedAt, &response.Clicks, &response.UserID)
	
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

// Delete URL
func (us *URLShortener) deleteURL(c *gin.Context) {
	user := us.getCurrentUser(c)
	if user == nil {
		c.JSON(http.StatusUnauthorized, gin.H{"error": "Not authenticated"})
		return
	}

	id := c.Param("id")

	// Verify URL belongs to user
	var urlUserID int
	err := us.db.QueryRow("SELECT user_id FROM urls WHERE id = ?", id).Scan(&urlUserID)
	if err != nil {
		if err == sql.ErrNoRows {
			c.JSON(http.StatusNotFound, gin.H{"error": "URL not found"})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
		return
	}

	if urlUserID != user.ID {
		c.JSON(http.StatusForbidden, gin.H{"error": "Not authorized to delete this URL"})
		return
	}

	_, err = us.db.Exec("DELETE FROM urls WHERE id = ?", id)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to delete URL"})
		return
	}

	c.JSON(http.StatusOK, gin.H{"message": "URL deleted successfully"})
}

// List all URLs
func (us *URLShortener) listURLs(c *gin.Context) {
	user := us.getCurrentUser(c)
	var rows *sql.Rows
	var err error

	if user != nil {
		// If user is logged in, show only their URLs
		rows, err = us.db.Query("SELECT id, short_code, original_url, created_at, clicks FROM urls WHERE user_id = ? ORDER BY created_at DESC", user.ID)
	} else {
		// If not logged in, show all URLs (or you might want to return empty)
		rows, err = us.db.Query("SELECT id, short_code, original_url, created_at, clicks FROM urls ORDER BY created_at DESC")
	}

	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
		return
	}
	defer rows.Close()

	var urls []URLResponse
	for rows.Next() {
		var url URLResponse
		err := rows.Scan(&url.ID, &url.ShortCode, &url.OriginalURL, &url.CreatedAt, &url.Clicks)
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

func main() {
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
	r.LoadHTMLGlob("templates/*")

	// Setup session store
	store := cookie.NewStore([]byte("secret"))
	r.Use(sessions.Sessions("urlshortener", store))

	// Add CORS middleware
	r.Use(func(c *gin.Context) {
		c.Header("Access-Control-Allow-Origin", "*")
		c.Header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
		c.Header("Access-Control-Allow-Headers", "Content-Type")
		
		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(204)
			return
		}
		
		c.Next()
	})

	// Static files
	r.Static("/static", "./static")

	// Routes
	r.GET("/", func(c *gin.Context) {
		user := urlShortener.getCurrentUser(c)
		if user != nil {
			c.Redirect(http.StatusFound, "/dashboard")
		} else {
			c.Redirect(http.StatusFound, "/login")
		}
	})
	r.GET("/signup", urlShortener.showSignup)
	r.POST("/signup", urlShortener.processSignup)
	r.GET("/login", urlShortener.showLogin)
	r.POST("/login", urlShortener.processLogin)
	r.GET("/logout", urlShortener.processLogout)
	r.GET("/dashboard", urlShortener.authRequired, urlShortener.showDashboard)

	// API routes
	r.GET("/health", urlShortener.healthCheck)
	r.POST("/shorten", urlShortener.createShortURL)
	r.GET("/urls", urlShortener.listURLs)
	r.GET("/stats/:code", urlShortener.getURLStats)
	r.DELETE("/urls/:id", urlShortener.authRequired, urlShortener.deleteURL)
	r.GET("/:code", urlShortener.redirectURL)

	// Start server
	log.Println("URL Shortener starting on :8080")
	log.Println("Web Pages:")
	log.Println("  GET  /signup - Signup page")
	log.Println("  GET  /login - Login page")
	log.Println("  GET  /dashboard - User dashboard")
	log.Println("API Endpoints:")
	log.Println("  POST /shorten - Create short URL")
	log.Println("  GET  /urls - List all URLs")
	log.Println("  GET  /stats/:code - Get URL statistics")
	log.Println("  DELETE /urls/:id - Delete a URL (authenticated)")
	log.Println("  GET  /:code - Redirect to original URL")
	log.Println("  GET  /health - Health check")
	
	if err := r.Run(":8080"); err != nil {
		log.Fatal("Failed to start server:", err)
	}
}
