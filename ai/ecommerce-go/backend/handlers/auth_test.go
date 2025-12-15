package handlers_test

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"github.com/gin-gonic/gin"
	"github.com/stretchr/testify/assert"
	"github.com/yourusername/ecommerce/database"
	"github.com/yourusername/ecommerce/handlers"
	"github.com/yourusername/ecommerce/models"
)

func TestRegister(t *testing.T) {
	// Setup
	db, err := database.InitDB()
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	database.DB = db

	router := gin.Default()
	router.POST("/register", handlers.Register)

	// Test valid registration
	w := httptest.NewRecorder()
	req, _ := http.NewRequest("POST", "/register", strings.NewReader(`{
		"username": "testuser",
		"email": "test@example.com",
		"password": "password123"
	}`))
	req.Header.Set("Content-Type", "application/json")

	router.ServeHTTP(w, req)
	assert.Equal(t, http.StatusCreated, w.Code)

	// Test duplicate email
	w = httptest.NewRecorder()
	req, _ = http.NewRequest("POST", "/register", strings.NewReader(`{
		"username": "testuser2",
		"email": "test@example.com",
		"password": "password123"
	}`))
	req.Header.Set("Content-Type", "application/json")

	router.ServeHTTP(w, req)
	assert.Equal(t, http.StatusBadRequest, w.Code)
}

func TestLogin(t *testing.T) {
	// Setup
	db, err := database.InitDB()
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	database.DB = db

	// Create test user
	hashedPassword, _ := bcrypt.GenerateFromPassword([]byte("password123"), bcrypt.DefaultCost)
	db.Exec("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", 
		"testuser", "test@example.com", string(hashedPassword))

	router := gin.Default()
	router.POST("/login", handlers.Login)

	// Test valid login
	w := httptest.NewRecorder()
	req, _ := http.NewRequest("POST", "/login", strings.NewReader(`{
		"email": "test@example.com",
		"password": "password123"
	}`))
	req.Header.Set("Content-Type", "application/json")

	router.ServeHTTP(w, req)
	assert.Equal(t, http.StatusOK, w.Code)
	assert.Contains(t, w.Body.String(), "token")

	// Test invalid password
	w = httptest.NewRecorder()
	req, _ = http.NewRequest("POST", "/login", strings.NewReader(`{
		"email": "test@example.com",
		"password": "wrongpassword"
	}`))
	req.Header.Set("Content-Type", "application/json")

	router.ServeHTTP(w, req)
	assert.Equal(t, http.StatusUnauthorized, w.Code)
}
