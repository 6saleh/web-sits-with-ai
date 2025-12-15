package routes

import (
    "go-web-api/internal/handlers"
    "github.com/gin-gonic/gin"
		"go-web-api/internal/middleware"
)

func Setup(r *gin.Engine) {
    r.POST("/api/register", handlers.Register)
    r.POST("/api/login", handlers.Login)
		
		r.GET("/", func(c *gin.Context) {
        c.JSON(200, gin.H{"message": "مرحباً!"})
    })
		 // مجموعة مسارات محمية
    protected := r.Group("/api")
    protected.Use(middleware.AuthMiddleware)
    {
        protected.GET("/profile", handlers.GetProfile)
    }
}
