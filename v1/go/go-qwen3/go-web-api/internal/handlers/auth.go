package handlers

import (
    "go-web-api/internal/models"
		"go-web-api/internal/db"
    "net/http"
    "time"

    "github.com/golang-jwt/jwt/v5"
    "golang.org/x/crypto/bcrypt"
    "gorm.io/gorm"

    "github.com/gin-gonic/gin"
)

var jwtKey = []byte("my_secret_key_12345") // ⚠️ غيرها في الإنتاج!

type LoginRequest struct {
    Email    string `json:"email"`
    Password string `json:"password"`
}

func Register(c *gin.Context) {
    var req LoginRequest
    if err := c.ShouldBindJSON(&req); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": "بيانات غير صحيحة"})
        return
    }

    hashedPassword, err := bcrypt.GenerateFromPassword([]byte(req.Password), bcrypt.DefaultCost)
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": "فشل التسجيل"})
        return
    }

    user := models.User{
        Email:    req.Email,
        Password: string(hashedPassword),
    }

    if err := db.DB.Create(&user).Error; err != nil {
        if err == gorm.ErrDuplicatedKey {
            c.JSON(http.StatusConflict, gin.H{"error": "البريد الإلكتروني مستخدم مسبقًا"})
            return
        }
        c.JSON(http.StatusInternalServerError, gin.H{"error": "خطأ في قاعدة البيانات"})
        return
    }

    c.JSON(http.StatusCreated, gin.H{"message": "تم التسجيل بنجاح"})
}

func Login(c *gin.Context) {
    var req LoginRequest
    if err := c.ShouldBindJSON(&req); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": "بيانات غير صحيحة"})
        return
    }

    var user models.User
    if err := db.DB.Where("email = ?", req.Email).First(&user).Error; err != nil {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "البريد أو كلمة المرور غير صحيحة"})
        return
    }

    if err := bcrypt.CompareHashAndPassword([]byte(user.Password), []byte(req.Password)); err != nil {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "البريد أو كلمة المرور غير صحيحة"})
        return
    }

   // إنشاء المطالبات (Claims)
    expirationTime := time.Now().Add(24 * time.Hour)
    claims := &jwt.MapClaims{
        "email":    user.Email,
        "exp":      expirationTime.Unix(), // وقت الانتهاء
        "iat":      time.Now().Unix(),     // وقت الإصدار
        "sub":      "auth",                // الموضوع
    }

    token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
    tokenString, err := token.SignedString(jwtKey)
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": "فشل إنشاء التوكن"})
        return
    }

    c.JSON(http.StatusOK, gin.H{
        "token":   tokenString,
        "message": "تم الدخول بنجاح",
    })
}
