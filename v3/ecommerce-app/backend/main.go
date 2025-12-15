package main

import (
	"fmt"
	"log"
	"os"

	"github.com/gin-gonic/gin"
	"github.com/joho/godotenv"

	"github.com/cobecode7/ecommerce-backend/database"
)

func main() {
	// تحميل متغيرات البيئة
	err := godotenv.Load()
	if err != nil {
		log.Println("⚠️ .env file not found, continuing with environment variables")
	}

	// الاتصال بقاعدة البيانات
	db, err := database.Connect()
	if err != nil {
		log.Fatalf("❌ Failed to connect to database: %v", err)
	}
	defer db.Close()

	// إعداد السيرفر
	r := gin.Default()

	// نقطة اختبار
	r.GET("/", func(c *gin.Context) {
		c.JSON(200, gin.H{
			"message": "Welcome to Go E-Commerce API 🚀",
		})
	})

	// تشغيل السيرفر
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	fmt.Printf("🚀 Server is running on http://localhost:%s\n", port)
	if err := r.Run(":" + port); err != nil {
		log.Fatalf("❌ Failed to start server: %v", err)
	}
}
