package main

import (
	"blog-app/handlers"
	"blog-app/middleware"
	"blog-app/models"
	"log"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/sqlite"
	"gorm.io/gorm"
)

var db *gorm.DB

func main() {
	// Step 1: Initialize database connection
	var err error
	db, err = gorm.Open(sqlite.Open("blog.db"), &gorm.Config{})
	if err != nil {
		log.Fatal("Failed to connect to database:", err)
	}

	// Step 2: Auto-migrate database tables
	err = db.AutoMigrate(&models.User{}, &models.Post{})
	if err != nil {
		log.Fatal("Failed to migrate database:", err)
	}

	// Step 3: Initialize Gin router
	r := gin.Default()

	// Step 4: Load HTML templates
	r.LoadHTMLGlob("templates/*")
	r.Static("/static", "./static")

	// Step 5: Initialize handlers with database
	authHandler := handlers.NewAuthHandler(db)
	blogHandler := handlers.NewBlogHandler(db)
	dashboardHandler := handlers.NewDashboardHandler(db)

	// Step 6: Public routes (no authentication required)
	r.GET("/", blogHandler.GetAllPosts)
	r.GET("/post/:id", blogHandler.GetPost)
	r.GET("/login", authHandler.LoginPage)
	r.POST("/login", authHandler.Login)
	r.GET("/signup", authHandler.SignupPage)
	r.POST("/signup", authHandler.Signup)

	// Step 7: Protected routes (authentication required)
	protected := r.Group("/")
	protected.Use(middleware.AuthMiddleware())
	{
		protected.GET("/dashboard", dashboardHandler.Dashboard)
		protected.GET("/create-post", dashboardHandler.CreatePostPage)
		protected.POST("/create-post", dashboardHandler.CreatePost)
		protected.GET("/edit-post/:id", dashboardHandler.EditPostPage)
		protected.POST("/edit-post/:id", dashboardHandler.EditPost)
		protected.POST("/delete-post/:id", dashboardHandler.DeletePost)
		protected.POST("/logout", authHandler.Logout)
	}

	// Step 8: Start server
	log.Println("Server starting on :8080")
	r.Run(":8080")
}
