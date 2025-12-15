# Makefile - للتطوير المحلي مع قواعد البيانات في كونتينر
# تأكد أن كل سطر أمر يبدأ بـ TAB وليس spaces

.PHONY: db-up db-down migrate-up migrate-down migrate-create run test fmt lint clean

# تشغيل قواعد البيانات فقط (PostgreSQL + Redis)
db-up:
	docker-compose -f docker-compose.db.yml up -d
	@echo "✅ PostgreSQL & Redis started on localhost:5432 & :6379"

# إيقاف قواعد البيانات
db-down:
	docker-compose -f docker-compose.db.yml down
	@echo "🛑 Database containers stopped"

# تشغيل المهجرات (تلقائيًا على localhost)
migrate-up:
	migrate -path migrations -database "postgres://postgres:postgres@localhost:5432/ecommerce_db?sslmode=disable" up

# تراجع عن آخر مهجرة
migrate-down:
	migrate -path migrations -database "postgres://postgres:postgres@localhost:5432/ecommerce_db?sslmode=disable" down 1

# إنشاء مهجرة جديدة
migrate-create:
	@read -p "Enter migration name: " name; \
	migrate create -ext sql -dir migrations -seq $$name

# تشغيل التطبيق محليًا (بدون Docker)
run:
	go run cmd/api/main.go

# تنسيق الكود
fmt:
	go fmt ./...
	@echo "💅 Code formatted"

# تحليل الكود
lint:
	golangci-lint run

# تشغيل الاختبارات
test:
	go test -v ./...

# تنظيف شامل
clean:
	docker-compose -f docker-compose.db.yml down -v
	docker system prune -f
	@echo "🧹 All cleaned up"

# بيئة تطوير كاملة
dev: db-up migrate-up run
	@echo "🚀 Development environment ready!"
