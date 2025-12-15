package main

import (
    "github.com/gin-gonic/gin"
		"net/http"
		"strings"
)

type Product struct {
    ID    int     `json:"id"`
    Name  string  `json:"name"`
    Price float64 `json:"price"`
}

var products = []Product{
    {ID: 1, Name: "سماعة", Price: 19.99},
    {ID: 2, Name: "شاشة", Price: 199.99},
    {ID: 3, Name: "فأرة", Price: 9.99},
}

func main() {
    r := gin.Default()

    r.GET("/", func(c *gin.Context) {
        c.String(200, "مرحباً من Gin!")
    })
		
		type LoginRequest struct {
    Email    string `json:"email"`
    Password string `json:"password"`
}

r.Use(func(c *gin.Context) {
    c.Header("Access-Control-Allow-Origin", "http://localhost:5173")
    c.Header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
    c.Header("Access-Control-Allow-Headers", "Content-Type")
    if c.Request.Method == "OPTIONS" {
        c.AbortWithStatus(204)
        return
    }
    c.Next()
})

r.POST("/api/login", func(c *gin.Context) {
    var req LoginRequest
    if err := c.ShouldBindJSON(&req); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{
            "error": "بيانات غير صحيحة",
        })
        return
    }

    // هنا يمكنك التحقق من قاعدة بيانات لاحقًا
    // الآن نُجري تحقق بسيط
    if req.Email == "admin@example.com" && req.Password == "123456" {
        c.JSON(http.StatusOK, gin.H{
            "message": "تم تسجيل الدخول بنجاح",
            "user":    gin.H{"email": req.Email},
        })
        return
    }

    c.JSON(http.StatusUnauthorized, gin.H{
        "error": "البريد أو كلمة المرور غير صحيحة",
    })
})

    r.GET("/api/products", func(c *gin.Context) {
        c.JSON(200, products)
    })
		
		r.GET("/api/products/search", func(c *gin.Context) {
    query := c.Query("q")
    if query == "" {
        c.JSON(400, gin.H{
            "error": "الرجاء إدخال مصطلح بحث",
        })
        return
    }

    var results []Product
    for _, p := range products {
        if strings.Contains(strings.ToLower(p.Name), strings.ToLower(query)) {
            results = append(results, p)
        }
    }

    c.JSON(200, gin.H{
        "query":   query,
        "results": results,
    })
})

    r.Run(":8080")
}
