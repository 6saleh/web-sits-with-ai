package middleware

import (
    //"go-web-api/internal/models"
    "net/http"
    "strings"

    "github.com/golang-jwt/jwt/v5"
    "github.com/gin-gonic/gin"
		"os"
)

//var jwtKey = []byte("my_secret_key_12345") // ⚠️ يجب أن يكون في ملف .env
var jwtKey = []byte(os.Getenv("JWT_SECRET"))

func AuthMiddleware(c *gin.Context) {
    // 1. استخراج التوكن من الهيدر
    authHeader := c.GetHeader("Authorization")
    if authHeader == "" {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "مُطلوب توكن للوصول"})
        c.Abort()
        return
    }

    // 2. تحقق من التنسيق: "Bearer <token>"
    parts := strings.Split(authHeader, " ")
    if len(parts) != 2 || parts[0] != "Bearer" {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "تنسيق التوكن غير صحيح"})
        c.Abort()
        return
    }

    tokenString := parts[1]

    // 3. تحقق من صلاحية التوكن
    claims := &jwt.MapClaims{}
    token, err := jwt.ParseWithClaims(tokenString, claims, func(token *jwt.Token) (interface{}, error) {
        return jwtKey, nil
    })

    if err != nil || !token.Valid {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "توكن غير صالح أو منتهي"})
        c.Abort()
        return
    }

    // 4. (اختياري) حفظ البريد في السياق لاستخدامه لاحقًا
    email, ok := (*claims)["email"].(string)
    if !ok {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "بيانات المستخدم غير متوفرة"})
        c.Abort()
        return
    }

    // حفظ البريد في السياق
    c.Set("email", email)

    // 5. السماح بالاستمرار
    c.Next()
}
