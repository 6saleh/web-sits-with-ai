package handlers

import (
	"net/http"

	"github.com/gin-gonic/gin"
	"ecommerce-platform/internal/usecase/auth"
)

type UserHandler struct {
userUC *auth.UserUseCase
}

// NewUserHandler يعيد instance جديدة
func NewUserHandler(userUC *auth.UserUseCase) *UserHandler {
return &UserHandler{userUC: userUC}
}

// RegisterRequest نموذج البيانات الواردة
type RegisterRequest struct {
Email     string `json:"email" binding:"required,email"`
Password  string `json:"password" binding:"required,min=8"`
FirstName string `json:"first_name" binding:"required"`
LastName  string `json:"last_name" binding:"required"`
}

// Register handler
func (h *UserHandler) Register(c *gin.Context) {
var req RegisterRequest
if err := c.ShouldBindJSON(&req); err != nil {
c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
return
}

if err := h.userUC.Register(c.Request.Context(), req.Email, req.Password, req.FirstName, req.LastName); err != nil {
if err.Error() == "email already exists" {
c.JSON(http.StatusConflict, gin.H{"error": "email already exists"})
return
}
c.JSON(http.StatusInternalServerError, gin.H{"error": "failed to register user"})
return
}

c.JSON(http.StatusCreated, gin.H{"message": "user created successfully"})
}

// LoginRequest نموذج البيانات الواردة لتسجيل الدخول
type LoginRequest struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required"`
}

// Login يتحقق من البيانات ويعيد JWT
func (h *UserHandler) Login(c *gin.Context) {
	var req LoginRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	token, err := h.userUC.Login(c.Request.Context(), req.Email, req.Password)
	if err != nil {
		c.JSON(http.StatusUnauthorized, gin.H{"error": err.Error()})
		return
	}

	c.JSON(http.StatusOK, gin.H{"token": token})
}
