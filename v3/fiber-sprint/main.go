package main

import (
	"github.com/gofiber/fiber/v2"
)



func main() {
	db = initDB()
	app := fiber.New()

	// تسجيل مستخدم ديمو (email: admin@test.com / pw: 1234)
	db.FirstOrCreate(&User{Email: "admin@test.com"}, User{
		Email:    "admin@test.com",
		Password: "$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi", // "1234" مشفر
		Role:     "admin",
	})

	// مسارات عامة
	app.Post("/register", registerHandler) // نضيفها لاحقاً إن أردت
	app.Post("/login", loginHandler)
	app.Post("/refresh", refreshHandler)

	// مسارات محمية
	protected := app.Group("/api", JWTProtected())

	// 1) أي مستخدم (admin أو user)
	protected.Get("/profile", func(c *fiber.Ctx) error {
		userID := c.Locals("sub").(float64)
		role := c.Locals("role").(string)
		return c.JSON(fiber.Map{"user_id": userID, "role": role})
	})

	// 2) فقط Admin
	admin := protected.Group("/admin", RoleMiddleware("admin"))
	admin.Get("/stats", func(c *fiber.Ctx) error {
		return c.JSON(fiber.Map{"message": "إحصائيات المشرف"})
	})

	app.Listen(":3000")
}
