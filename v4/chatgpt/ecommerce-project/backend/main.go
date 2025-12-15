package main

import (
	"context"
	"fmt"
	"log"
	"net/http"
	"os"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/jackc/pgx/v5/pgxpool"
)

type Product struct {
	ID          int       `json:"id"`
	Name        string    `json:"name"`
	Description string    `json:"description"`
	Price       float64   `json:"price"`
	CreatedAt   time.Time `json:"created_at"`
}

// جلب رابط الاتصال من متغيرات البيئة أو تجميعه يدوياً
func getDatabaseURL() string {
	if url := os.Getenv("DATABASE_URL"); url != "" {
		return url
	}
	user := os.Getenv("POSTGRES_USER")
	pass := os.Getenv("POSTGRES_PASSWORD")
	host := os.Getenv("POSTGRES_HOST")
	port := os.Getenv("POSTGRES_PORT")
	db := os.Getenv("POSTGRES_DB")
	return fmt.Sprintf("postgres://%s:%s@%s:%s/%s", user, pass, host, port, db)
}

// الاتصال بقاعدة البيانات مع إعادة المحاولة حتى 10 مرات
func connectDBWithRetry() (*pgxpool.Pool, error) {
	dsn := getDatabaseURL()
	var pool *pgxpool.Pool
	var err error
	for i := 0; i < 10; i++ {
		ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		pool, err = pgxpool.New(ctx, dsn)
		cancel()
		if err == nil {
			// التحقق من أن قاعدة البيانات مستجيبة
			ctxPing, cancelPing := context.WithTimeout(context.Background(), 2*time.Second)
			err = pool.Ping(ctxPing)
			cancelPing()
			if err == nil {
				log.Println("✅ Connected to database successfully!")
				return pool, nil
			}
		}
		log.Printf("⏳ DB connect failed (attempt %d/10): %v — retrying in 3s", i+1, err)
		time.Sleep(3 * time.Second)
	}
	return nil, err
}

func main() {
	// الاتصال بقاعدة البيانات
	dbpool, err := connectDBWithRetry()
	if err != nil {
		log.Fatalf("❌ cannot connect to db: %v", err)
	}
	defer dbpool.Close()

	// إنشاء الجدول إذا لم يكن موجود
	_, err = dbpool.Exec(context.Background(), `
	CREATE TABLE IF NOT EXISTS products (
		id serial PRIMARY KEY,
		name text NOT NULL,
		description text,
		price numeric(10,2) NOT NULL,
		created_at timestamptz DEFAULT now()
	)`)
	if err != nil {
		log.Fatalf("❌ create table error: %v", err)
	}

	// إضافة منتج تجريبي إذا الجدول فارغ
	var cnt int
	row := dbpool.QueryRow(context.Background(), "SELECT count(*) FROM products")
	if err := row.Scan(&cnt); err == nil {
		if cnt == 0 {
			_, _ = dbpool.Exec(context.Background(),
				"INSERT INTO products (name, description, price) VALUES ($1,$2,$3)",
				"Sample Gold Ring", "A simple sample product", 199.99)
		}
	}

	// إعداد السيرفر
	r := gin.Default()

	// السماح بالوصول من أي متصفح (CORS)
	r.Use(func(c *gin.Context) {
		c.Writer.Header().Set("Access-Control-Allow-Origin", "*")
		c.Writer.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
		c.Writer.Header().Set("Access-Control-Allow-Headers", "Origin, Content-Type, Authorization")
		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(http.StatusNoContent)
			return
		}
		c.Next()
	})

	// نقطة اختبار
	r.GET("/ping", func(c *gin.Context) {
		c.JSON(200, gin.H{"message": "pong"})
	})

	// جلب كل المنتجات
	r.GET("/products", func(c *gin.Context) {
		rows, err := dbpool.Query(context.Background(),
			"SELECT id, name, description, price, created_at FROM products")
		if err != nil {
			c.JSON(500, gin.H{"error": err.Error()})
			return
		}
		defer rows.Close()

		products := []Product{}
		for rows.Next() {
			var p Product
			if err := rows.Scan(&p.ID, &p.Name, &p.Description, &p.Price, &p.CreatedAt); err != nil {
				c.JSON(500, gin.H{"error": err.Error()})
				return
			}
			products = append(products, p)
		}
		c.JSON(200, products)
	})

	// تشغيل السيرفر
	addr := ":8080"
	log.Printf("🚀 Backend server starting on %s ...", addr)
	if err := r.Run(addr); err != nil {
		log.Fatalf("❌ server error: %v", err)
	}
}
