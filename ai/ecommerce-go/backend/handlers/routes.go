package handlers

import (
	"github.com/gin-gonic/gin"
)

func SetupRoutes(router *gin.Engine) {
	api := router.Group("/api")
	{
		// Auth routes
		api.POST("/register", Register)
		api.POST("/login", Login)

		// Product routes
		api.GET("/products", GetProducts)
		api.GET("/products/:id", GetProduct)

		// Protected routes
		protected := api.Group("/")
		protected.Use(AuthMiddleware())
		{
			// Product management (admin only)
			protected.POST("/products", AdminMiddleware(), CreateProduct)
			protected.PUT("/products/:id", AdminMiddleware(), UpdateProduct)
			protected.DELETE("/products/:id", AdminMiddleware(), DeleteProduct)

			// Order routes
			protected.POST("/orders", CreateOrder)
			protected.GET("/orders", GetUserOrders)
		}
	}
}
