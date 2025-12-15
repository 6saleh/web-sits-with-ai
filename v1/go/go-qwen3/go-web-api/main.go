package main

import (
    "go-web-api/internal/db"
    "go-web-api/internal/models"
    "go-web-api/internal/routes"
    "log"
    "os" // ✅ تم إضافته

    "github.com/gin-gonic/gin"
)

func main() {
    // الاتصال بقاعدة البيانات
    if err := db.Connect(); err != nil {
        log.Fatal("فشل الاتصال بقاعدة البيانات:", err)
    }

    // الهجرة (إنشاء الجدول)
    if err := db.DB.AutoMigrate(&models.User{}); err != nil {
        log.Fatal("فشل الهجرة:", err)
    }

    // إنشاء مثيل Gin
    r := gin.Default() // ✅ تم تعريف r هنا

    // CORS Middleware
    r.Use(func(c *gin.Context) {
        c.Header("Access-Control-Allow-Origin", "http://localhost:5173")
        c.Header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        c.Header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        if c.Request.Method == "OPTIONS" {
            c.AbortWithStatus(204)
            return
        }
        c.Next()
    })

    // تحميل المسارات
    routes.Setup(r)

    // دعم PORT من البيئة
    port := os.Getenv("PORT")
    if port == "" {
        port = "8080"
    }

    // تشغيل الخادم
    r.Run(":" + port)
}
