package handlers

import(
		"net/http"
		"github.com/gin-gonic/gin"
	)

func GetProfile(c *gin.Context) {
    email, _ := c.Get("email") // تم وضعه من middleware
    c.JSON(http.StatusOK, gin.H{
        "message": "هذه بياناتك الشخصية",
        "email":   email,
    })
}
