#!/usr/bin/env bash
# ==============================================================
# init_project.sh
# سكربت لإنشاء مشروع eCommerce جاهز للتشغيل (Go + Gin + pgx) و (Vue 3 + Vite + Tailwind)
# سينشئ بنية المجلدات، ملفات المصدر، Dockerfiles، و docker-compose.
# كل خطوة مشروحة باللغة العربية داخل السكربت للمبتدئ.
# ==============================================================

set -e  # أي أمر يفشل يوقف السكربت فورًا - لتفادي حالات غير متوقعة

ROOT_DIR="ecommerce-project"

echo "1) إنشاء مجلد المشروع: ${ROOT_DIR}"
mkdir -p "${ROOT_DIR}"
cd "${ROOT_DIR}" || exit

# --------------------------
# ملفات جذرية مفيدة
# --------------------------
echo "2) إنشاء .dockerignore و .env و README"
cat > .dockerignore <<'EOF'
# الملفات التي لن تدخل في بناء صور Docker
node_modules
frontend/node_modules
**/dist
.git
.env
.DS_Store
EOF

# ملف متغيرات البيئة (يستخدمه docker-compose و backend)
cat > .env <<'EOF'
# PostgreSQL credentials used by docker-compose and the backend
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=ecommerce
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Optional: full URL (constructed automatically by backend if unset)
DATABASE_URL=postgres://postgres:postgres@db:5432/ecommerce
EOF

cat > README.md <<'EOF'
Simple eCommerce starter (Go + Gin + pgx) + (Vue 3 + Vite + Tailwind)

How to run:
1. chmod +x init_project.sh && ./init_project.sh
2. docker compose up --build

APIs:
- GET /ping
- GET /products
EOF

# --------------------------
# docker-compose
# --------------------------
echo "3) إنشاء docker-compose.yml (قاعدة بيانات + backend + frontend)"
cat > docker-compose.yml <<'EOF'
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    volumes:
      - db_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  backend:
    build:
      context: .
      dockerfile: dockerfiles/backend.Dockerfile
    env_file: .env
    depends_on:
      - db
    ports:
      - "8080:8080"

  frontend:
    build:
      context: .
      dockerfile: dockerfiles/frontend.Dockerfile
    ports:
      - "5173:5173"
    depends_on:
      - backend

volumes:
  db_data:
EOF

# --------------------------
# مجلدات Backend
# --------------------------
echo "4) إنشاء مجلد backend وهيكله (api, config, models, database, services, utils)"
mkdir -p backend/api/{handlers,routes,middleware}
mkdir -p backend/{config,models,database,services,utils}

echo "4.1) إنشاء ملف go.mod — يعرّف الموديول وإصدار Go"
cat > backend/go.mod <<'EOF'
module ecommerce-project/backend

go 1.22
EOF

echo "4.2) إنشاء backend/main.go — خادم Gin + اتصال pgx مع إعادة المحاولة"
cat > backend/main.go <<'EOF'
package main

// مثال مبسط لباك اند باستخدام Gin و pgx (pgxpool).
// يقوم بإنشاء جدول products إذا لم يكن موجوداً، ويعرض نقطتي نهاية:
// GET /ping    -> لإختبار أن الخادم يعمل
// GET /products -> إرجاع منتجات من قاعدة البيانات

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

// Product تمثيل بسيط لصف المنتج
type Product struct {
	ID          int       `json:"id"`
	Name        string    `json:"name"`
	Description string    `json:"description"`
	Price       float64   `json:"price"`
	CreatedAt   time.Time `json:"created_at"`
}

// getDatabaseURL يبني رابط الاتصال بقاعدة البيانات من المتغيرات البيئية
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

// connectDBWithRetry يحاول الاتصال بقاعدة البيانات عدة محاولات (مفيد أثناء تشغيل Docker)
func connectDBWithRetry() (*pgxpool.Pool, error) {
	dsn := getDatabaseURL()
	var pool *pgxpool.Pool
	var err error
	for i := 0; i < 10; i++ {
		ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		pool, err = pgxpool.New(ctx, dsn)
		cancel()
		if err == nil {
			return pool, nil
		}
		log.Printf("DB connect failed (attempt %d/10): %v — retrying in 3s", i+1, err)
		time.Sleep(3 * time.Second)
	}
	return nil, err
}

func main() {
	// محاولة الاتصال بقاعدة البيانات مع إعادة المحاولة
	dbpool, err := connectDBWithRetry()
	if err != nil {
		log.Fatalf("cannot connect to db: %v", err)
	}
	defer dbpool.Close()

	// تأكد من وجود جدول products
	_, err = dbpool.Exec(context.Background(), `
	CREATE TABLE IF NOT EXISTS products (
		id serial PRIMARY KEY,
		name text NOT NULL,
		description text,
		price numeric(10,2) NOT NULL,
		created_at timestamptz DEFAULT now()
	)`)
	if err != nil {
		log.Fatalf("create table error: %v", err)
	}

	// لو الجدول فارغ، نضيف مثالاً واحداً لتجربة ال API
	var cnt int
	row := dbpool.QueryRow(context.Background(), "SELECT count(*) FROM products")
	if err := row.Scan(&cnt); err == nil {
		if cnt == 0 {
			_, _ = dbpool.Exec(context.Background(),
				"INSERT INTO products (name, description, price) VALUES ($1,$2,$3)",
				"Sample Gold Ring", "A simple sample product", 199.99)
		}
	}

	// إعداد Gin والـ CORS البسيط للتطوير
	r := gin.Default()
	r.Use(func(c *gin.Context) {
		// ملاحظة: هذا CORS عام (Allow all) لبيئة التطوير فقط.
		c.Writer.Header().Set("Access-Control-Allow-Origin", "*")
		c.Writer.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
		c.Writer.Header().Set("Access-Control-Allow-Headers", "Origin, Content-Type, Authorization")
		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(http.StatusNoContent)
			return
		}
		c.Next()
	})

	// اختبار سريع
	r.GET("/ping", func(c *gin.Context) {
		c.JSON(200, gin.H{"message": "pong"})
	})

	// استعلام المنتجات من قاعدة البيانات
	r.GET("/products", func(c *gin.Context) {
		rows, err := dbpool.Query(context.Background(), "SELECT id, name, description, price, created_at FROM products")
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

	// تشغيل السيرفر على المنفذ 8080
	addr := ":8080"
	log.Printf("Backend server starting on %s ...", addr)
	if err := r.Run(addr); err != nil {
		log.Fatalf("server error: %v", err)
	}
}
EOF

# --------------------------
# Dockerfile للـ Backend
# --------------------------
echo "5) إنشاء dockerfiles/backend.Dockerfile (multi-stage build لـ Go)"
mkdir -p dockerfiles
cat > dockerfiles/backend.Dockerfile <<'EOF'
# Builder image: يبني الباينري
FROM golang:1.22-alpine AS builder
RUN apk add --no-cache git
WORKDIR /src
# ننسخ ملفات go.mod ثم ننزل التبعيات لتحسين الكاش
COPY backend/go.mod backend/ .
WORKDIR /src/backend
RUN go env -w GOPROXY=https://proxy.golang.org,direct
RUN go mod download
# ننسخ باقي ملفات المشروع
COPY backend/ .
# نبني الباينري
RUN CGO_ENABLED=0 go build -o /app/backend .

# Runtime image: صورة صغيرة لتشغيل الباينري
FROM alpine:3.18
RUN apk add --no-cache ca-certificates
COPY --from=builder /app/backend /usr/local/bin/backend
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/backend"]
EOF

# --------------------------
# Frontend (Vue 3 + Vite + Tailwind)
# --------------------------
echo "6) إنشاء مجلد frontend وملف package.json وملفات Vite وTailwind"
mkdir -p frontend/src/assets frontend/src/components frontend/src/views frontend/src/router

cat > frontend/package.json <<'EOF'
{
  "name": "ecommerce-frontend",
  "version": "0.0.1",
  "private": true,
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview --port 5173"
  },
  "dependencies": {
    "vue": "^3.3.0"
  },
  "devDependencies": {
    "vite": "^5.0.0",
    "tailwindcss": "^3.5.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0",
    "@vitejs/plugin-vue": "^4.0.0"
  }
}
EOF

cat > frontend/index.html <<'EOF'
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
    <title>eCommerce Frontend</title>
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.js"></script>
  </body>
</html>
EOF

cat > frontend/vite.config.js <<'EOF'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    host: true,
    port: 5173
  }
})
EOF

cat > frontend/tailwind.config.js <<'EOF'
module.exports = {
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  theme: {
    extend: {},
  },
  plugins: [],
}
EOF

cat > frontend/postcss.config.js <<'EOF'
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  }
}
EOF

cat > frontend/src/main.js <<'EOF'
// نقطة دخول Vue
import { createApp } from 'vue'
import App from './App.vue'
import './assets/style.css'

createApp(App).mount('#app')
EOF

cat > frontend/src/App.vue <<'EOF'
<template>
  <div class="p-6">
    <h1 class="text-2xl font-bold mb-4">eCommerce — Demo</h1>

    <div class="mb-4">
      <button @click="ping" class="px-4 py-2 bg-blue-500 text-white rounded">Ping backend</button>
      <span class="ml-3">{{ pingResult }}</span>
    </div>

    <div>
      <button @click="loadProducts" class="px-4 py-2 bg-green-500 text-white rounded">Load products</button>
    </div>

    <ul v-if="products.length" class="mt-4">
      <li v-for="p in products" :key="p.id" class="mb-3 p-3 border rounded">
        <div class="font-semibold">{{ p.name }} — ${{ p.price }}</div>
        <div class="text-sm text-gray-600">{{ p.description }}</div>
      </li>
    </ul>
  </div>
</template>

<script>
export default {
  data() {
    return {
      pingResult: '',
      products: []
    }
  },
  methods: {
    async ping() {
      try {
        const res = await fetch('http://localhost:8080/ping') // when running locally
        const data = await res.json()
        this.pingResult = data.message
      } catch (err) {
        this.pingResult = 'error'
        console.error(err)
      }
    },
    async loadProducts() {
      try {
        const res = await fetch('http://localhost:8080/products')
        this.products = await res.json()
      } catch (err) {
        console.error(err)
      }
    }
  }
}
</script>

<style>
/* فقط تنسيق بسيط (يمكن استبداله بتايلويند بالكامل) */
</style>
EOF

cat > frontend/src/assets/style.css <<'EOF'
@tailwind base;
@tailwind components;
@tailwind utilities;

/* إضافة قواعد CSS إضافية هنا */
body { font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue"; }
EOF

# --------------------------
# Dockerfile للـ Frontend
# --------------------------
echo "7) إنشاء dockerfiles/frontend.Dockerfile"
cat > dockerfiles/frontend.Dockerfile <<'EOF'
FROM node:20-alpine
WORKDIR /app/frontend
# انسخ فقط package.json أولاً للاستفادة من كاش Docker عند تثبيت الحزم
COPY frontend/package.json ./
RUN npm install
# انسخ باقي الملفات
COPY frontend/ ./
EXPOSE 5173
# تشغيل سيرفر التطوير Vite بحيث يقبل الاتصالات من أي عنوان
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
EOF

# --------------------------
# ملفات مساعدة داخل backend (placeholders)
# --------------------------
echo "8) ملفات .keep و place-holders داخل مجلدات backend/api"
echo "// handlers placeholder" > backend/api/handlers/.keep
echo "// routes placeholder" > backend/api/routes/.keep
echo "// middleware placeholder" > backend/api/middleware/.keep

# --------------------------
# نهاية
# --------------------------
echo "✅ تم إنشاء المشروع والملفات بنجاح داخل: $(pwd)"
echo ""
echo "===== تعليمات سريعة للتشغيل ====="
echo "1) اجعل السكربت قابلاً للتنفيذ (مرة واحدة): chmod +x init_project.sh"
echo "2) شغّل السكربت: ./init_project.sh  (إذا لم تشغله بالفعل)"
echo "3) شغل الحاويات: docker compose up --build"
echo ""
echo "بعد التشغيل افتح:"
echo "- الواجهة: http://localhost:5173"
echo "- API ping: http://localhost:8080/ping"
echo "- API products: http://localhost:8080/products"
echo ""
echo "ملاحظة: قد يستغرق الإقلاع الأول بعض الوقت لأن Docker سيحمّل التبعيات ويبني الصور."

