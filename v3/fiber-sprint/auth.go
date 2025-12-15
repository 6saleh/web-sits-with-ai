// auth.go
package main

import (
"time"

"github.com/gofiber/fiber/v2"
"github.com/golang-jwt/jwt/v5"
"golang.org/x/crypto/bcrypt"
)

// 1) سر التوقيع (احفظه في ENV لاحقاً)
var jwtSecret = []byte("super-secret-key")

// 2) نموذج الـ Claims (البيانات داخل التوكن)
type Claims struct {
UserID uint `json:"user_id"`
jwt.RegisteredClaims
}

// 3) دالة توليد توكن جديد
func generateToken(userID uint) (string, error) {
claims := Claims{
UserID: userID,
RegisteredClaims: jwt.RegisteredClaims{
ExpiresAt: jwt.NewNumericDate(time.Now().Add(30 * time.Minute)),
IssuedAt:  jwt.NewNumericDate(time.Now()),
},
}
token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
return token.SignedString(jwtSecret)
}

// auth.go
const (
	accessTokenExpiry  = 15 * time.Minute
	refreshTokenExpiry = 7 * 24 * time.Hour
)

// توليد Access Token (قصير المدى)
func generateAccessToken(userID uint, role string) (string, error) {
	claims := jwt.MapClaims{
		"sub":  userID,
		"role": role,
		"exp":  time.Now().Add(accessTokenExpiry).Unix(),
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(jwtSecret)
}

// توليد Refresh Token (طويل المدى)
func generateRefreshToken() string {
	b := make([]byte, 32)
	rand.Read(b)
	return fmt.Sprintf("%x", b)
}

// auth.go
func loginHandler(c *fiber.Ctx) error {
	type loginReq struct {
		Email    string `json:"email"`
		Password string `json:"password"`
	}
	var req loginReq
	if err := c.BodyParser(&req); err != nil {
		return c.Status(400).JSON(fiber.Map{"error": "بيانات غير صالحة"})
	}

	var user User
	if err := db.Where("email = ?", req.Email).First(&user).Error; err != nil {
		return c.Status(401).JSON(fiber.Map{"error": "بيانات تسجيل خاطئة"})
	}
	if !checkPassword(user.Password, req.Password) {
		return c.Status(401).JSON(fiber.Map{"error": "بيانات تسجيل خاطئة"})
	}
	
	func hashPassword(pw string) (string, error) {
	bytes, err := bcrypt.GenerateFromPassword([]byte(pw), bcrypt.DefaultCost)
	return string(bytes), err
}

func checkPassword(hashed, pw string) bool {
	return bcrypt.CompareHashAndPassword([]byte(hashed), []byte(pw)) == nil
}

	// توليد التوكنات
	accessToken, _ := generateAccessToken(user.ID, user.Role)
	refreshToken := generateRefreshToken()

	// تخزين Refresh Token
	db.Create(&RefreshToken{Token: refreshToken, UserID: user.ID})

	return c.JSON(fiber.Map{
		"access_token":  accessToken,
		"refresh_token": refreshToken,
		"role":          user.Role,
	})
}


// auth.go
func refreshHandler(c *fiber.Ctx) error {
	type refreshReq struct {
		RefreshToken string `json:"refresh_token"`
	}
	var req refreshReq
	if err := c.BodyParser(&req); err != nil {
		return c.Status(400).JSON(fiber.Map{"error": "refresh token مطلوب"})
	}

	var rt RefreshToken
	if err := db.Where("token = ?", req.RefreshToken).First(&rt).Error; err != nil {
		return c.Status(401).JSON(fiber.Map{"error": "refresh token غير صالح"})
	}

	var user User
	db.First(&user, rt.UserID)

	accessToken, _ := generateAccessToken(user.ID, user.Role)
	return c.JSON(fiber.Map{"access_token": accessToken})
}

// auth.go
func RoleMiddleware(allowedRoles ...string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		userRole := c.Locals("role").(string)
		for _, r := range allowedRoles {
			if userRole == r {
				return c.Next()
			}
		}
		return c.Status(403).JSON(fiber.Map{"error": "ممنوع الوصول"})
	}
}

// 4) Middleware لفحص التوكن
func JWTProtected() fiber.Handler {
return func(c *fiber.Ctx) error {
// استخراج الـ Authorization header
authHeader := c.Get("Authorization")
if authHeader == "" {
return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{
"error": "Missing token",
})
}

// التأكد من أنه Bearer <token>
if len(authHeader) < 7 || authHeader[:7] != "Bearer " {
return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{
"error": "Invalid token format",
})
}
tokenStr := authHeader[7:]

// التحقق من التوكن
token, err := jwt.ParseWithClaims(tokenStr, &Claims{}, func(token *jwt.Token) (interface{}, error) {
return jwtSecret, nil
})
if err != nil || !token.Valid {
return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{
"error": "Invalid or expired token",
})
}



// إرفاق الـ claims في context لاستخدامها لاحقاً
claims := token.Claims.(*Claims)
c.Locals("userID", claims.UserID)
return c.Next()
}
}
