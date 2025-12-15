package main

import (
	"context"
	"database/sql"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"
	_ "github.com/lib/pq"

	"ecommerce-platform/internal/delivery/http/handlers"
	"ecommerce-platform/internal/repository/postgres"
	"ecommerce-platform/internal/usecase/auth"
)

func main() {

	dsn := "file:ecommerce.db?_fk=true"

	db, err := sql.Open("postgres", dsn)
	if err != nil {
		log.Fatalf("❌ DB connect error: %v", err)
	}
	defer db.Close()

	// 2. تجهيز المكونات
	userRepo := postgres.NewUserRepository(db)
	userUC := auth.NewUserUseCase(userRepo)
	userHandler := handlers.NewUserHandler(userUC)

	// 3. إعداد Router
	router := gin.Default()
	api := router.Group("/api/v1")
	{
		api.POST("/auth/register", userHandler.Register)
		api.POST("/auth/login", userHandler.Login)
		api.GET("/health", func(c *gin.Context) {
			c.JSON(http.StatusOK, gin.H{"status": "ok"})
		})
	}

	// 4. تشغيل الخادم
	srv := &http.Server{Addr: ":8080", Handler: router}
	go func() {
		log.Println("🚀 Server on :8080")
		if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			log.Fatalf("❌ Server error: %v", err)
		}
	}()

	// 5. إيقاف آمن
	quit := make(chan os.Signal, 1)
	signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
	<-quit
	log.Println("🛑 Shutting down...")
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	if err := srv.Shutdown(ctx); err != nil {
		log.Fatalf("❌ Shutdown error: %v", err)
	}
}
