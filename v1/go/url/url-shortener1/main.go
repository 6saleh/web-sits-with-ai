package main

import (
	"crypto/rand"
	"database/sql"
	"encoding/base64"
	"log"
	"net/http"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	_ "github.com/mattn/go-sqlite3"
)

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
	return err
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

	// Insert into database
	_, err := us.db.Exec(
		"INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
		shortCode, req.URL,
	)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to create short URL"})
		return
	}

	// Return response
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

// List all URLs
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

	// Add CORS middleware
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

	// Serve static files (HTML, CSS, JS)
	r.Static("/static", "./static")
	r.StaticFile("/", "./static/index.html")
	r.StaticFile("/favicon.ico", "./static/favicon.ico")

	// API Routes
	api := r.Group("/api")
	{
		api.GET("/health", urlShortener.healthCheck)
		api.POST("/shorten", urlShortener.createShortURL)
		api.GET("/urls", urlShortener.listURLs)
		api.GET("/stats/:code", urlShortener.getURLStats)
	}

	// Short URL redirect (must be last to avoid conflicts)
	r.GET("/:code", urlShortener.redirectURL)

	// Start server
	log.Println("URL Shortener starting on :8080")
	log.Println("API Endpoints:")
	log.Println("  POST /shorten - Create short URL")
	log.Println("  GET  /urls - List all URLs")
	log.Println("  GET  /stats/:code - Get URL statistics")
	log.Println("  GET  /:code - Redirect to original URL")
	log.Println("  GET  /health - Health check")
	
	if err := r.Run(":8080"); err != nil {
		log.Fatal("Failed to start server:", err)
	}
}
