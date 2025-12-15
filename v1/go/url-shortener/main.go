package main

import (
	"crypto/rand"
	"database/sql"
	"encoding/base64"
	"fmt"
	//"html/template"
	"log"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/gorilla/sessions"
	_ "github.com/mattn/go-sqlite3"
	"golang.org/x/crypto/bcrypt"
)

var store = sessions.NewCookieStore([]byte("your-secret-key-change-this-in-production"))

type URLShortener struct {
	db *sql.DB
}

type User struct {
	ID       int    `json:"id"`
	Username string `json:"username"`
	Email    string `json:"email"`
	Password string `json:"-"`
}

type URLRequest struct {
	URL string `json:"url" form:"url" binding:"required"`
}

type URLResponse struct {
	ID          int       `json:"id"`
	ShortURL    string    `json:"short_url"`
	OriginalURL string    `json:"original_url"`
	ShortCode   string    `json:"short_code"`
	CreatedAt   time.Time `json:"created_at"`
	Clicks      int       `json:"clicks"`
	UserID      int       `json:"user_id"`
}

type SignupRequest struct {
	Username string `json:"username" form:"username" binding:"required"`
	Email    string `json:"email" form:"email" binding:"required,email"`
	Password string `json:"password" form:"password" binding:"required,min=6"`
}

type LoginRequest struct {
	Username string `json:"username" form:"username" binding:"required"`
	Password string `json:"password" form:"password" binding:"required"`
}

// Initialize database with users table
func (us *URLShortener) initDB() error {
	// Create users table
	userQuery := `
	CREATE TABLE IF NOT EXISTS users (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		username TEXT UNIQUE NOT NULL,
		email TEXT UNIQUE NOT NULL,
		password TEXT NOT NULL,
		created_at DATETIME DEFAULT CURRENT_TIMESTAMP
	)`
	
	// Create urls table with user_id foreign key
	urlQuery := `
	CREATE TABLE IF NOT EXISTS urls (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		short_code TEXT UNIQUE NOT NULL,
		original_url TEXT NOT NULL,
		user_id INTEGER NOT NULL,
		created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
		clicks INTEGER DEFAULT 0,
		FOREIGN KEY (user_id) REFERENCES users (id)
	)`

	if _, err := us.db.Exec(userQuery); err != nil {
		return err
	}
	
	if _, err := us.db.Exec(urlQuery); err != nil {
		return err
	}

	return nil
}

// Generate random short code
func generateShortCode() string {
	bytes := make([]byte, 6)
	rand.Read(bytes)
	
	encoded := base64.URLEncoding.EncodeToString(bytes)
	shortCode := strings.ReplaceAll(encoded, "=", "")
	shortCode = strings.ReplaceAll(shortCode, "+", "")
	shortCode = strings.ReplaceAll(shortCode, "/", "")
	
	if len(shortCode) > 6 {
		shortCode = shortCode[:6]
	}
	
	return shortCode
}

// URL validation
func isValidURL(url string) bool {
	return strings.HasPrefix(url, "http://") || strings.HasPrefix(url, "https://")
}

// Hash password
func hashPassword(password string) (string, error) {
	bytes, err := bcrypt.GenerateFromPassword([]byte(password), 14)
	return string(bytes), err
}

// Check password
func checkPasswordHash(password, hash string) bool {
	err := bcrypt.CompareHashAndPassword([]byte(hash), []byte(password))
	return err == nil
}

// Get user from session
func getUserFromSession(c *gin.Context) (*User, error) {
	session, err := store.Get(c.Request, "user-session")
	if err != nil {
		return nil, err
	}
	
	userID, ok := session.Values["user_id"].(int)
	if !ok {
		return nil, fmt.Errorf("user not authenticated")
	}
	
	return &User{ID: userID}, nil
}

// Auth middleware
func authMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		session, err := store.Get(c.Request, "user-session")
		if err != nil {
			c.Redirect(http.StatusFound, "/login")
			c.Abort()
			return
		}
		
		userID, ok := session.Values["user_id"].(int)
		if !ok || userID == 0 {
			c.Redirect(http.StatusFound, "/login")
			c.Abort()
			return
		}
		
		c.Set("user_id", userID)
		c.Next()
	}
}

// Signup handler
func (us *URLShortener) signup(c *gin.Context) {
	if c.Request.Method == "GET" {
		c.HTML(http.StatusOK, "signup.html", gin.H{
			"title": "Sign Up",
		})
		return
	}

	var req SignupRequest
	if err := c.ShouldBind(&req); err != nil {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{
			"title": "Sign Up",
			"error": "Invalid form data",
		})
		return
	}

	// Check if user already exists
	var exists bool
	err := us.db.QueryRow("SELECT EXISTS(SELECT 1 FROM users WHERE username = ? OR email = ?)", req.Username, req.Email).Scan(&exists)
	if err != nil {
		c.HTML(http.StatusInternalServerError, "signup.html", gin.H{
			"title": "Sign Up",
			"error": "Database error",
		})
		return
	}

	if exists {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{
			"title": "Sign Up",
			"error": "Username or email already exists",
		})
		return
	}

	// Hash password
	hashedPassword, err := hashPassword(req.Password)
	if err != nil {
		c.HTML(http.StatusInternalServerError, "signup.html", gin.H{
			"title": "Sign Up",
			"error": "Failed to process password",
		})
		return
	}

	// Insert user
	_, err = us.db.Exec(
		"INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
		req.Username, req.Email, hashedPassword,
	)
	if err != nil {
		c.HTML(http.StatusInternalServerError, "signup.html", gin.H{
			"title": "Sign Up",
			"error": "Failed to create user",
		})
		return
	}

	c.HTML(http.StatusOK, "signup.html", gin.H{
		"title":   "Sign Up",
		"success": "Account created successfully! Please login.",
	})
}

// Login handler
func (us *URLShortener) login(c *gin.Context) {
	if c.Request.Method == "GET" {
		c.HTML(http.StatusOK, "login.html", gin.H{
			"title": "Login",
		})
		return
	}

	var req LoginRequest
	if err := c.ShouldBind(&req); err != nil {
		c.HTML(http.StatusBadRequest, "login.html", gin.H{
			"title": "Login",
			"error": "Invalid form data",
		})
		return
	}

	// Get user from database
	var user User
	err := us.db.QueryRow(
		"SELECT id, username, email, password FROM users WHERE username = ?",
		req.Username,
	).Scan(&user.ID, &user.Username, &user.Email, &user.Password)

	if err != nil {
		c.HTML(http.StatusUnauthorized, "login.html", gin.H{
			"title": "Login",
			"error": "Invalid username or password",
		})
		return
	}

	// Check password
	if !checkPasswordHash(req.Password, user.Password) {
		c.HTML(http.StatusUnauthorized, "login.html", gin.H{
			"title": "Login",
			"error": "Invalid username or password",
		})
		return
	}

	// Create session
	session, err := store.Get(c.Request, "user-session")
	if err != nil {
		c.HTML(http.StatusInternalServerError, "login.html", gin.H{
			"title": "Login",
			"error": "Failed to create session",
		})
		return
	}

	session.Values["user_id"] = user.ID
	session.Values["username"] = user.Username
	session.Save(c.Request, c.Writer)

	c.Redirect(http.StatusFound, "/dashboard")
}

// Logout handler
func (us *URLShortener) logout(c *gin.Context) {
	session, err := store.Get(c.Request, "user-session")
	if err != nil {
		c.Redirect(http.StatusFound, "/login")
		return
	}

	session.Values["user_id"] = nil
	session.Options.MaxAge = -1
	session.Save(c.Request, c.Writer)

	c.Redirect(http.StatusFound, "/login")
}

// Dashboard handler
func (us *URLShortener) dashboard(c *gin.Context) {
	userID, _ := c.Get("user_id")

	// Get user info
	var username string
	us.db.QueryRow("SELECT username FROM users WHERE id = ?", userID).Scan(&username)

	// Get user's URLs
	rows, err := us.db.Query(
		"SELECT id, short_code, original_url, created_at, clicks FROM urls WHERE user_id = ? ORDER BY created_at DESC",
		userID,
	)
	if err != nil {
		c.HTML(http.StatusInternalServerError, "dashboard.html", gin.H{
			"title": "Dashboard",
			"error": "Failed to load URLs",
		})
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

	c.HTML(http.StatusOK, "dashboard.html", gin.H{
		"title":    "Dashboard",
		"username": username,
		"urls":     urls,
		"count":    len(urls),
	})
}

// Create short URL (requires authentication)
func (us *URLShortener) createShortURL(c *gin.Context) {
	userID, exists := c.Get("user_id")
	if !exists {
		c.JSON(http.StatusUnauthorized, gin.H{"error": "User not authenticated"})
		return
	}

	var req URLRequest
	if err := c.ShouldBind(&req); err != nil {
		if c.GetHeader("Content-Type") == "application/json" {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid request format"})
		} else {
			c.Redirect(http.StatusFound, "/dashboard?error=Invalid URL format")
		}
		return
	}

	// Validate URL
	if !isValidURL(req.URL) {
		if c.GetHeader("Content-Type") == "application/json" {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Invalid URL format. Must start with http:// or https://"})
		} else {
			c.Redirect(http.StatusFound, "/dashboard?error=Invalid URL format")
		}
		return
	}

	// Generate unique short code
	var shortCode string
	for {
		shortCode = generateShortCode()

		var exists bool
		err := us.db.QueryRow("SELECT EXISTS(SELECT 1 FROM urls WHERE short_code = ?)", shortCode).Scan(&exists)
		if err != nil {
			if c.GetHeader("Content-Type") == "application/json" {
				c.JSON(http.StatusInternalServerError, gin.H{"error": "Database error"})
			} else {
				c.Redirect(http.StatusFound, "/dashboard?error=Database error")
			}
			return
		}

		if !exists {
			break
		}
	}

	// Insert into database
	_, err := us.db.Exec(
		"INSERT INTO urls (short_code, original_url, user_id) VALUES (?, ?, ?)",
		shortCode, req.URL, userID,
	)
	if err != nil {
		if c.GetHeader("Content-Type") == "application/json" {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create short URL"})
		} else {
			c.Redirect(http.StatusFound, "/dashboard?error=Failed to create short URL")
		}
		return
	}

	if c.GetHeader("Content-Type") == "application/json" {
		response := URLResponse{
			ShortURL:    "http://localhost:8080/" + shortCode,
			OriginalURL: req.URL,
			ShortCode:   shortCode,
			CreatedAt:   time.Now(),
			Clicks:      0,
		}
		c.JSON(http.StatusCreated, response)
	} else {
		c.Redirect(http.StatusFound, "/dashboard?success=URL shortened successfully")
	}
}

// Delete URL
func (us *URLShortener) deleteURL(c *gin.Context) {
	userID, _ := c.Get("user_id")
	urlID := c.Param("id")

	// Convert string to int
	id, err := strconv.Atoi(urlID)
	if err != nil {
		c.Redirect(http.StatusFound, "/dashboard?error=Invalid URL ID")
		return
	}

	// Delete URL (only if it belongs to the user)
	result, err := us.db.Exec("DELETE FROM urls WHERE id = ? AND user_id = ?", id, userID)
	if err != nil {
		c.Redirect(http.StatusFound, "/dashboard?error=Failed to delete URL")
		return
	}

	rowsAffected, _ := result.RowsAffected()
	if rowsAffected == 0 {
		c.Redirect(http.StatusFound, "/dashboard?error=URL not found or unauthorized")
		return
	}

	c.Redirect(http.StatusFound, "/dashboard?success=URL deleted successfully")
}

// Redirect to original URL (public)
func (us *URLShortener) redirectURL(c *gin.Context) {
	shortCode := c.Param("code")

	var originalURL string
	err := us.db.QueryRow("SELECT original_url FROM urls WHERE short_code = ?", shortCode).Scan(&originalURL)
	if err != nil {
		if err == sql.ErrNoRows {
			c.HTML(http.StatusNotFound, "404.html", gin.H{
				"title": "Not Found",
				"error": "Short URL not found",
			})
			return
		}
		c.HTML(http.StatusInternalServerError, "error.html", gin.H{
			"title": "Error",
			"error": "Database error",
		})
		return
	}

	// Increment click count
	_, err = us.db.Exec("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", shortCode)
	if err != nil {
		log.Printf("Failed to increment clicks: %v", err)
	}

	c.Redirect(http.StatusMovedPermanently, originalURL)
}

// Home page
func (us *URLShortener) home(c *gin.Context) {
	c.HTML(http.StatusOK, "index.html", gin.H{
		"title": "URL Shortener",
	})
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

	// Static files
	r.Static("/static", "./static")

	// CORS middleware
	r.Use(func(c *gin.Context) {
		c.Header("Access-Control-Allow-Origin", "*")
		c.Header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
		c.Header("Access-Control-Allow-Headers", "Content-Type")

		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(204)
			return
		}

		c.Next()
	})

	// Public routes
	r.GET("/", urlShortener.home)
	r.GET("/health", urlShortener.healthCheck)
	r.GET("/signup", urlShortener.signup)
	r.POST("/signup", urlShortener.signup)
	r.GET("/login", urlShortener.login)
	r.POST("/login", urlShortener.login)
	r.GET("/:code", urlShortener.redirectURL)

	// Protected routes
	protected := r.Group("/")
	protected.Use(authMiddleware())
	{
		protected.GET("/dashboard", urlShortener.dashboard)
		protected.POST("/shorten", urlShortener.createShortURL)
		protected.DELETE("/url/:id", urlShortener.deleteURL)
		protected.GET("/logout", urlShortener.logout)
	}

	// Start server
	log.Println("URL Shortener with Authentication starting on :8080")
	log.Println("Web Pages:")
	log.Println(" GET / - Home page")
	log.Println(" GET /signup - Sign up page")
	log.Println(" GET /login - Login page")
	log.Println(" GET /dashboard - User dashboard (protected)")
	log.Println("API Endpoints:")
	log.Println(" POST /shorten - Create short URL (protected)")
	log.Println(" DELETE /url/:id - Delete URL (protected)")
	log.Println(" GET /:code - Redirect to original URL")
	log.Println(" GET /health - Health check")

	if err := r.Run(":8080"); err != nil {
		log.Fatal("Failed to start server:", err)
	}
}
