
// handlers/auth.go - Authentication handlers
package handlers

import (
	"blog-app/middleware"
	"blog-app/models"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

// AuthHandler handles authentication related requests
type AuthHandler struct {
	db *gorm.DB
}

// NewAuthHandler creates a new AuthHandler
func NewAuthHandler(db *gorm.DB) *AuthHandler {
	return &AuthHandler{db: db}
}

// LoginPage renders the login page
func (h *AuthHandler) LoginPage(c *gin.Context) {
	c.HTML(http.StatusOK, "login.html", gin.H{
		"title": "Login",
	})
}

// Login handles user login
func (h *AuthHandler) Login(c *gin.Context) {
	var loginData struct {
		Email    string `form:"email" binding:"required,email"`
		Password string `form:"password" binding:"required"`
	}

	// Bind form data
	if err := c.ShouldBind(&loginData); err != nil {
		c.HTML(http.StatusBadRequest, "login.html", gin.H{
			"error": "Please provide valid email and password",
		})
		return
	}

	// Find user by email
	user, err := models.GetUserByEmail(h.db, loginData.Email)
	if err != nil {
		c.HTML(http.StatusUnauthorized, "login.html", gin.H{
			"error": "Invalid email or password",
		})
		return
	}

	// Check password
	if !user.CheckPassword(loginData.Password) {
		c.HTML(http.StatusUnauthorized, "login.html", gin.H{
			"error": "Invalid email or password",
		})
		return
	}

	// Generate JWT token
	token, err := middleware.GenerateToken(user.ID, user.Username)
	if err != nil {
		c.HTML(http.StatusInternalServerError, "login.html", gin.H{
			"error": "Failed to generate token",
		})
		return
	}

	// Set token as HTTP-only cookie
	c.SetCookie("token", token, 3600*24, "/", "", false, true) // 24 hours

	// Redirect to dashboard
	c.Redirect(http.StatusFound, "/dashboard")
}

// SignupPage renders the signup page
func (h *AuthHandler) SignupPage(c *gin.Context) {
	c.HTML(http.StatusOK, "signup.html", gin.H{
		"title": "Sign Up",
	})
}

// Signup handles user registration
func (h *AuthHandler) Signup(c *gin.Context) {
	var signupData struct {
		Username string `form:"username" binding:"required,min=3"`
		Email    string `form:"email" binding:"required,email"`
		Password string `form:"password" binding:"required,min=6"`
	}

	// Bind form data
	if err := c.ShouldBind(&signupData); err != nil {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{
			"error": "Please provide valid information (username min 3 chars, password min 6 chars)",
		})
		return
	}

	// Check if user already exists
	existingUser, _ := models.GetUserByEmail(h.db, signupData.Email)
	if existingUser != nil {
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{
			"error": "User with this email already exists",
		})
		return
	}

	// Create new user
	user, err := models.CreateUser(h.db, signupData.Username, signupData.Email, signupData.Password)
	if err != nil {
		errorMsg := "Failed to create user"
		if strings.Contains(err.Error(), "UNIQUE constraint failed") {
			if strings.Contains(err.Error(), "username") {
				errorMsg = "Username already taken"
			} else if strings.Contains(err.Error(), "email") {
				errorMsg = "Email already registered"
			}
		}
		c.HTML(http.StatusBadRequest, "signup.html", gin.H{
			"error": errorMsg,
		})
		return
	}

	// Generate JWT token
	token, err := middleware.GenerateToken(user.ID, user.Username)
	if err != nil {
		c.HTML(http.StatusInternalServerError, "signup.html", gin.H{
			"error": "Failed to generate token",
		})
		return
	}

	// Set token as HTTP-only cookie
	c.SetCookie("token", token, 3600*24, "/", "", false, true) // 24 hours

	// Redirect to dashboard
	c.Redirect(http.StatusFound, "/dashboard")
}

// Logout handles user logout
func (h *AuthHandler) Logout(c *gin.Context) {
	// Clear the token cookie
	c.SetCookie("token", "", -1, "/", "", false, true)
	
	// Redirect to home page
	c.Redirect(http.StatusFound, "/")
}
