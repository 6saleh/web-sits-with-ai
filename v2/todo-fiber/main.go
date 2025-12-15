// main.go
package main

import "github.com/gofiber/fiber/v2"

func main() {
	app := fiber.New() // تعليق: إنشاء instance من Fiber

	app.Get("/", func(c *fiber.Ctx) error {
		return c.SendString("Hello, World from Fiber & Go!")
	})

	app.Listen(":3000") // تعليق: تشغيل السيرفر على المنفذ 3000
}
